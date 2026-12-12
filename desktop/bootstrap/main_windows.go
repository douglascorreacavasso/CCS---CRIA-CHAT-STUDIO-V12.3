package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	_ "embed"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
	"time"
	"unicode/utf16"
	"unsafe"
)

//go:embed payload.zip
var payload []byte

const version = "0.12.21"
const pyVersion = "3.13.14"
const nodeVersion = "22.23.5"
const electronVersion = "45.6.1"

var user32 = syscall.NewLazyDLL("user32.dll")
var kernel32 = syscall.NewLazyDLL("kernel32.dll")
var messageBox = user32.NewProc("MessageBoxW")

func wide(s string) *uint16 { p, _ := syscall.UTF16PtrFromString(s); return p }
func ptr(s string) uintptr  { return uintptr(unsafe.Pointer(wide(s))) }
func box(s string, flags uintptr) uintptr {
	r, _, _ := messageBox.Call(0, ptr(s), ptr("Cria Chat Studio"), flags)
	return r
}
func exists(p string) bool  { f, e := os.Stat(p); return e == nil && !f.IsDir() }
func same(a, b string) bool { return strings.EqualFold(filepath.Clean(a), filepath.Clean(b)) }
func hidden(cmd *exec.Cmd) {
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000}
}
func run(log io.Writer, name string, args ...string) error {
	c := exec.Command(name, args...)
	hidden(c)
	c.Stdout = log
	c.Stderr = log
	c.Stdin = nil
	if e := c.Run(); e != nil {
		return fmt.Errorf("%s: %w", filepath.Base(name), e)
	}
	return nil
}
func runPS(log io.Writer, script string, env ...string) error {
	u := utf16.Encode([]rune(script))
	b := make([]byte, len(u)*2)
	for i, x := range u {
		b[2*i] = byte(x)
		b[2*i+1] = byte(x >> 8)
	}
	shell := filepath.Join(os.Getenv("SystemRoot"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
	c := exec.Command(shell, "-NoLogo", "-NoProfile", "-NonInteractive", "-EncodedCommand", base64.StdEncoding.EncodeToString(b))
	hidden(c)
	c.Env = append(os.Environ(), env...)
	c.Stdout = log
	c.Stderr = log
	return c.Run()
}
func extract(z *zip.Reader, dest string) error {
	if len(z.File) > 20000 {
		return errors.New("Arquivo compactado excede o limite de entradas")
	}
	var total uint64
	for _, f := range z.File {
		if strings.Contains(f.Name, "\\") || strings.Contains(f.Name, ":") || f.Mode()&os.ModeSymlink != 0 {
			return errors.New("Entrada compactada inválida: " + f.Name)
		}
		target := filepath.Join(dest, filepath.FromSlash(f.Name))
		rel, e := filepath.Rel(dest, target)
		if e != nil || filepath.IsAbs(rel) || rel == ".." || strings.HasPrefix(rel, ".."+string(os.PathSeparator)) {
			return errors.New("Caminho inválido no pacote")
		}
		if f.FileInfo().IsDir() {
			if e = os.MkdirAll(target, 0755); e != nil {
				return e
			}
			continue
		}
		total += f.UncompressedSize64
		if total > 2<<30 {
			return errors.New("Pacote expandido excede 2 GB")
		}
		if e = os.MkdirAll(filepath.Dir(target), 0755); e != nil {
			return e
		}
		r, e := f.Open()
		if e != nil {
			return e
		}
		w, e := os.OpenFile(target, os.O_WRONLY|os.O_CREATE|os.O_TRUNC, 0644)
		if e != nil {
			r.Close()
			return e
		}
		n, e := io.Copy(w, io.LimitReader(r, int64(f.UncompressedSize64)+1))
		ce := w.Close()
		r.Close()
		if e != nil {
			return e
		}
		if ce != nil {
			return ce
		}
		if uint64(n) != f.UncompressedSize64 {
			return errors.New("Tamanho inválido na extração")
		}
	}
	return nil
}
func extractFile(src, dest string) error {
	z, e := zip.OpenReader(src)
	if e != nil {
		return e
	}
	defer z.Close()
	return extract(&z.Reader, dest)
}

var client = &http.Client{Timeout: 20 * time.Minute, CheckRedirect: func(r *http.Request, via []*http.Request) error {
	if len(via) > 8 || r.URL.Scheme != "https" {
		return errors.New("Redirecionamento inválido")
	}
	return nil
}}

func shaFile(p string) string {
	f, e := os.Open(p)
	if e != nil {
		return ""
	}
	defer f.Close()
	h := sha256.New()
	if _, e = io.Copy(h, f); e != nil {
		return ""
	}
	return hex.EncodeToString(h.Sum(nil))
}

var downloadProgress func(int64, int64)

type progressWriter struct {
	n, total int64
	last     time.Time
}

func (p *progressWriter) Write(b []byte) (int, error) {
	p.n += int64(len(b))
	if downloadProgress != nil && (time.Since(p.last) > 150*time.Millisecond || p.n == p.total) {
		downloadProgress(p.n, p.total)
		p.last = time.Now()
	}
	return len(b), nil
}
func download(url, dest, hash string, limit int64) error {
	if len(hash) != 64 {
		return errors.New("Hash de download inválido")
	}
	if strings.EqualFold(shaFile(dest), hash) {
		return nil
	}
	if e := os.MkdirAll(filepath.Dir(dest), 0755); e != nil {
		return e
	}
	r, e := client.Get(url)
	if e != nil {
		return e
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return fmt.Errorf("Download %s: HTTP %d", url, r.StatusCode)
	}
	if r.ContentLength > limit {
		return errors.New("Download excede o limite")
	}
	tmp := dest + ".part"
	defer os.Remove(tmp)
	w, e := os.Create(tmp)
	if e != nil {
		return e
	}
	h := sha256.New()
	n, e := io.Copy(io.MultiWriter(w, h, &progressWriter{total: r.ContentLength}), io.LimitReader(r.Body, limit+1))
	ce := w.Close()
	if e != nil {
		return e
	}
	if ce != nil {
		return ce
	}
	if n > limit || !strings.EqualFold(hex.EncodeToString(h.Sum(nil)), hash) {
		return errors.New("Falha de integridade SHA-256: " + url)
	}
	os.Remove(dest)
	return os.Rename(tmp, dest)
}
func pipWheel(dest string) error {
	const ver = "25.3"
	r, e := client.Get("https://pypi.org/pypi/pip/" + ver + "/json")
	if e != nil {
		return e
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return fmt.Errorf("PyPI: HTTP %d", r.StatusCode)
	}
	var j struct {
		URLs []struct {
			Filename string            `json:"filename"`
			URL      string            `json:"url"`
			Digests  map[string]string `json:"digests"`
		} `json:"urls"`
	}
	if e = json.NewDecoder(io.LimitReader(r.Body, 2<<20)).Decode(&j); e != nil {
		return e
	}
	for _, a := range j.URLs {
		if a.Filename == "pip-"+ver+"-py3-none-any.whl" && strings.HasPrefix(a.URL, "https://files.pythonhosted.org/") {
			return download(a.URL, dest, a.Digests["sha256"], 10<<20)
		}
	}
	return errors.New("Pacote pip não encontrado")
}
func copyFile(src, dst string) error {
	if same(src, dst) {
		return nil
	}
	r, e := os.Open(src)
	if e != nil {
		return e
	}
	defer r.Close()
	w, e := os.Create(dst + ".new")
	if e != nil {
		return e
	}
	_, e = io.Copy(w, r)
	ce := w.Close()
	if e != nil {
		return e
	}
	if ce != nil {
		return ce
	}
	result, _, err := kernel32.NewProc("MoveFileExW").Call(ptr(dst+".new"),ptr(dst),0x1|0x8)
	if result==0{return fmt.Errorf("Não foi possível substituir o executável instalado (feche o Studio): %w",err)}
	return nil
}

type paths struct{ base, app, rt, data, logs, cache, exe, marker string }

func makePaths() paths {
	local := os.Getenv("LOCALAPPDATA")
	base := filepath.Join(local, "Programs", "CriaChatStudio")
	data := filepath.Join(local, "CriaChatStudio")
	return paths{base, filepath.Join(base, "app-"+version), filepath.Join(base, "runtime-"+version+"-"+runtime.GOARCH), filepath.Join(data, "dados_studio"), filepath.Join(data, "logs"), filepath.Join(data, "downloads"), filepath.Join(base, "Cria Chat Studio.exe"), filepath.Join(base, "installed-"+version+"-"+runtime.GOARCH+".ok")}
}
func valid(p paths) bool {
	return exists(p.marker) && exists(p.exe) && exists(filepath.Join(p.app, "desktop", "source_main.cjs")) && exists(filepath.Join(p.rt, "python", "python.exe")) && exists(filepath.Join(p.rt, "node.exe")) && exists(filepath.Join(p.rt, "electron", "electron.exe"))
}
func install(p *paths, self string, log io.Writer, status func(string, int)) error {
	step := func(s string, p int) {
		downloadProgress = nil
		fmt.Fprintln(log, time.Now().Format(time.RFC3339), s)
		status(s, p)
	}
	track := func(name string, start, end int) {
		downloadProgress = func(n, total int64) {
			p := start
			detail := fmt.Sprintf(setupText("%s — %.1f MB recebidos"), name, float64(n)/1048576)
			if total > 0 {
				p = start + int(n*int64(end-start)/total)
				if p > end {
					p = end
				}
				detail = fmt.Sprintf(setupText("%s — %.1f / %.1f MB (%d%% do arquivo)"), name, float64(n)/1048576, float64(total)/1048576, n*100/total)
			}
			status(detail, p)
		}
	}
	defer func() { downloadProgress = nil }()
	for _, d := range []string{p.base, p.app, p.rt, p.data, p.logs, p.cache} {
		if e := os.MkdirAll(d, 0755); e != nil {
			return e
		}
	}
	os.Remove(p.marker)
	step(setupText("1/7 — Copiando o programa..."), 2)
	z, e := zip.NewReader(bytes.NewReader(payload), int64(len(payload)))
	if e != nil {
		return e
	}
	if e = extract(z, p.app); e != nil {
		return e
	}
	// Reuse an already installed compatible runtime without downloading again.
	if e = run(log, filepath.Join(p.rt,"python","python.exe"), filepath.Join(p.app,"desktop","source_smoke.py"), p.app, filepath.Join(p.rt,"node.exe")); e == nil && exists(filepath.Join(p.rt,"electron","electron.exe")) {
		step(setupText("Ambiente instalado validado; atualizando somente o programa..."), 90)
		return finishInstall(*p,self,log,step)
	}
	p.rt=filepath.Join(p.base,"runtime-"+version+"-"+runtime.GOARCH); if e=os.MkdirAll(p.rt,0755);e!=nil{return e}
	// x64 Python on Windows ARM64 deliberately uses Windows 11 x64 emulation for binary wheel compatibility.
	step(setupText("2/7 — Baixando Python privado..."), 8)
	track("Python", 8, 17)
	pyzip := filepath.Join(p.cache, "python-"+pyVersion+"-embed-amd64.zip")
	if e = download("https://www.python.org/ftp/python/"+pyVersion+"/python-"+pyVersion+"-embed-amd64.zip", pyzip, "90b4e5b9898b72d744650524bff92377c367f44bd5fbd09e3148656c080ad907", 40<<20); e != nil {
		return e
	}
	step(setupText("Extraindo Python..."), 18)
	pyDir := filepath.Join(p.rt, "python")
	if e = extractFile(pyzip, pyDir); e != nil {
		return e
	}
	site := filepath.Join(pyDir, "Lib", "site-packages")
	if e = os.MkdirAll(site, 0755); e != nil {
		return e
	}
	if e = os.WriteFile(filepath.Join(pyDir, "python313._pth"), []byte("python313.zip\n.\nLib\\site-packages\nimport site\n"), 0644); e != nil {
		return e
	}
	step(setupText("3/7 — Instalando as bibliotecas Python..."), 20)
	track(setupText("Gerenciador de bibliotecas"), 20, 24)
	pip := filepath.Join(p.cache, "pip-25.3.whl")
	if e = pipWheel(pip); e != nil {
		return e
	}
	if e = extractFile(pip, site); e != nil {
		return e
	}
	step(setupText("Instalando bibliotecas (o tempo varia com a conexão)..."), 25)
	python := filepath.Join(pyDir, "python.exe")
	if e = run(log, python, "-m", "pip", "--isolated", "install", "--disable-pip-version-check", "--no-input", "--only-binary=:all:", "--index-url", "https://pypi.org/simple", "--target", site, "--upgrade", "-r", filepath.Join(p.app, "requirements-runtime.txt")); e != nil {
		return e
	}
	step(setupText("4/7 — Baixando Node.js..."), 38)
	arch := "x64"
	nh := "247e9693d316da9857e44990e5e11709f596f18112251b8026ec6eed80bdf38a"
	eh := "e7677a96d51a3c6f4eb6b3d9fc68600f50720e31b9d9ce2f5afab1bbe091348d"
	if runtime.GOARCH == "arm64" {
		arch = "arm64"
		nh = "c2eaa48231229b966bfef21554df203221862a9fc94ec2a6908aad5eaa6c0ba0"
		eh = "f359c6cd94b73532a42a4d2837994ccf52c45afb59b592dac12279f24476edc9"
	}
	track("Node.js", 38, 53)
	node := filepath.Join(p.rt, "node.exe")
	if e = download("https://nodejs.org/dist/v"+nodeVersion+"/win-"+arch+"/node.exe", node, nh, 150<<20); e != nil {
		return e
	}
	step(setupText("5/7 — Baixando a janela desktop Electron..."), 54)
	track("Electron", 54, 83)
	ename := "electron-v" + electronVersion + "-win32-" + arch + ".zip"
	ezip := filepath.Join(p.cache, ename)
	if e = download("https://github.com/electron/electron/releases/download/v"+electronVersion+"/"+ename, ezip, eh, 350<<20); e != nil {
		return e
	}
	step(setupText("Extraindo a janela desktop..."), 84)
	if e = extractFile(ezip, filepath.Join(p.rt, "electron")); e != nil {
		return e
	}
	step(setupText("6/7 — Verificando as dependências e o motor..."), 88)
	if e = run(log, node, "--version"); e != nil {
		return e
	}
	if e = run(log, python, filepath.Join(p.app, "desktop", "source_smoke.py"), p.app, node); e != nil {
		return e
	}
	return finishInstall(*p,self,log,step)
}
func finishInstall(p paths,self string,log io.Writer,step func(string,int)) error {
 var e error
	step(setupText("7/7 — Criando o executável instalado e atalhos..."), 96)
	if e = copyFile(self, p.exe); e != nil {
		return e
	}
	if e = runPS(log, `$ErrorActionPreference='Stop'; $w=New-Object -ComObject WScript.Shell; $desktop=[Environment]::GetFolderPath('Desktop'); $menu=[Environment]::GetFolderPath('Programs'); foreach($dir in @($desktop,$menu)){if($dir){$s=$w.CreateShortcut((Join-Path $dir 'Cria Chat Studio.lnk'));$s.TargetPath=$env:CC_EXE;$s.WorkingDirectory=$env:CC_BASE;$s.IconLocation=$env:CC_EXE+',0';$s.Description='Cria Chat Studio';$s.Save()}}`, "CC_EXE="+p.exe, "CC_BASE="+p.base); e != nil {
		return fmt.Errorf("Falha ao criar atalhos: %w", e)
	}
	if e = os.WriteFile(p.marker, []byte(version+"\n"+filepath.Base(p.rt)+"\n"), 0644); e != nil {
		return e
	}
	step(setupText("Instalação concluída. Abrindo o Studio..."), 100)
	return nil
}
func launch(p paths) error {
	log, e := os.OpenFile(filepath.Join(p.logs, "launcher.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0644)
	if e != nil {
		return e
	}
	defer log.Close()
	c := exec.Command(filepath.Join(p.rt, "electron", "electron.exe"), filepath.Join(p.app, "desktop"))
	c.Dir = p.app
	c.Env = append(os.Environ(), "CRIA_CHAT_DATA="+p.data, "CRIA_CHAT_RUNTIME="+p.rt, "CRIA_CHAT_LOGS="+p.logs)
	c.Stdout = log
	c.Stderr = log
	return c.Run()
}
func main() {
	ui, _, _ := kernel32.NewProc("GetUserDefaultUILanguage").Call()
	setupEnglish, repair := setupOptions(uint16(ui), os.Args[1:])
	setupUseEnglish = setupEnglish
	if os.Getenv("LOCALAPPDATA") == "" {
		box(setupText("Pasta de usuário do Windows não disponível."), 0x10)
		return
	}
	p := makePaths()
	// Select compatible installed runtime for this architecture. The previous release used identical dependencies.
	if !exists(p.marker) {
        for _, old := range []string{"0.12.10","0.12.9","0.12.8","0.12.7","0.12.6","0.12.5","0.12.4","0.12.3","0.12.2","0.12.1"} {
            marker:=filepath.Join(p.base,"installed-"+old+"-"+runtime.GOARCH+".ok")
            raw,err:=os.ReadFile(marker);if err!=nil{continue}
            oldrt:=filepath.Join(p.base,"runtime-"+old+"-"+runtime.GOARCH)
            parts:=strings.Split(strings.TrimSpace(string(raw)),"\n");if len(parts)==2 {n:=parts[1];if filepath.Base(n)==n && strings.HasPrefix(n,"runtime-") && strings.HasSuffix(n,"-"+runtime.GOARCH) {oldrt=filepath.Join(p.base,n)}}
            if exists(filepath.Join(oldrt,"python","python.exe")) && exists(filepath.Join(oldrt,"node.exe")) && exists(filepath.Join(oldrt,"electron","electron.exe")) {p.rt=oldrt;break}
        }
	} else if raw,err:=os.ReadFile(p.marker); err==nil { parts:=strings.Split(strings.TrimSpace(string(raw)),"\n");if len(parts)==2 { n:=parts[1];if filepath.Base(n)==n && strings.HasPrefix(n,"runtime-") && strings.HasSuffix(n,"-"+runtime.GOARCH) { p.rt=filepath.Join(p.base,n) } } }

	self, e := os.Executable()
	if e != nil {
		box(e.Error(), 0x10)
		return
	}
	os.MkdirAll(p.logs, 0755)
	var cv1,cv2,cv3 int;fmt.Sscanf(version,"%d.%d.%d",&cv1,&cv2,&cv3)
	markers,_:=filepath.Glob(filepath.Join(p.base,"installed-*-"+runtime.GOARCH+".ok"))
	for _,m:=range markers { var a,b,c int;fmt.Sscanf(filepath.Base(m),"installed-%d.%d.%d-",&a,&b,&c);if a*1000000+b*1000+c>cv1*1000000+cv2*1000+cv3 && exists(p.exe) && !same(self,p.exe) { if err:=exec.Command(p.exe).Start();err!=nil{box(err.Error(),0x10)};return } }

	if valid(p) && !repair {
		if e = launch(p); e != nil {
			box(setupText("Não foi possível abrir o Studio: ")+e.Error()+setupText("\nRegistro: ")+filepath.Join(p.logs, "launcher.log")+setupText("\nPara reparar, feche o Studio e execute o instalador com --repair."), 0x10)
		}
		return
	}
	mutex, _, er := kernel32.NewProc("CreateMutexW").Call(0, 1, ptr("Local\\CriaChatStudioSetup"))
	if mutex == 0 {
		box(setupText("Não foi possível iniciar a instalação."), 0x10)
		return
	}
	defer kernel32.NewProc("CloseHandle").Call(mutex)
	if er == syscall.Errno(183) {
		box(setupText("Já existe uma instalação em andamento."), 0x40)
		return
	}

	f, e := os.OpenFile(filepath.Join(p.logs, "install.log"), os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0644)
	if e != nil {
		box(e.Error(), 0x10)
		return
	}
	e = progress(p.base, func(update func(string, int)) error { return install(&p, self, f, update) })
	f.Close()
	if e == errCancelled {
		return
	}
	if e != nil {
		box(setupText("Instalação interrompida: ")+e.Error()+setupText("\n\nRegistro: ")+filepath.Join(p.logs, "install.log")+setupText("\nExecute novamente para tentar outra vez."), 0x10)
		return
	}
	if e = launch(p); e != nil {
		box(setupText("Instalado, mas a janela não abriu: ")+e.Error()+setupText("\nRegistro: ")+filepath.Join(p.logs, "launcher.log"), 0x10)
	}
}
