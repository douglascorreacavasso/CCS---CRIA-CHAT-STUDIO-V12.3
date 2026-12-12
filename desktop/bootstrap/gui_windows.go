package main

import (
	"errors"
	"fmt"
	"runtime"
	"syscall"
	"unsafe"
)

type wndclass struct {
	Style                              uint32
	WndProc                            uintptr
	ClsExtra, WndExtra                 int32
	Instance, Icon, Cursor, Background uintptr
	MenuName, ClassName                *uint16
}
type point struct{ X, Y int32 }
type msg struct {
	Hwnd           uintptr
	Message        uint32
	WParam, LParam uintptr
	Time           uint32
	Pt             point
	Private        uint32
}

var statusHandle, percentHandle, barHandle, startHandle, checkHandle, cancelHandle, termsHandle uintptr
var setupDone, started bool
var workStart func()
var sendMsg = user32.NewProc("SendMessageW")
var wndProc = syscall.NewCallback(func(hwnd uintptr, m uint32, w, l uintptr) uintptr {
	switch m {
	case 0x0111:
		switch w & 0xffff {
		case 101:
			if !started {
				r, _, _ := sendMsg.Call(checkHandle, 0x00f0, 0, 0)
				user32.NewProc("EnableWindow").Call(startHandle, r)
			}
			return 0
		case 102:
			if !started {
				r, _, _ := sendMsg.Call(checkHandle, 0x00f0, 0, 0)
				if r != 1 {
					return 0
				}
				started = true
				for _, h := range []uintptr{startHandle, checkHandle, cancelHandle} {
					user32.NewProc("EnableWindow").Call(h, 0)
				}
				workStart()
			}
			return 0
		case 103:
			if !started {
				user32.NewProc("DestroyWindow").Call(hwnd)
			}
			return 0
		}
	case 0x0010:
		if started && !setupDone {
			return 0
		}
		user32.NewProc("DestroyWindow").Call(hwnd)
		return 0
	case 0x8001:
		setupDone = true
		user32.NewProc("DestroyWindow").Call(hwnd)
		return 0
	case 0x0002:
		user32.NewProc("PostQuitMessage").Call(0)
		return 0
	}
	r, _, _ := user32.NewProc("DefWindowProcW").Call(hwnd, uintptr(m), w, l)
	return r
})
var errCancelled = errors.New("Instalação cancelada antes de iniciar")

func progress(destination string, work func(func(string, int)) error) error {
	runtime.LockOSThread()
	defer runtime.UnlockOSThread()
	setupDone = false
	started = false
	inst, _, _ := kernel32.NewProc("GetModuleHandleW").Call(0)
	cursor, _, _ := user32.NewProc("LoadCursorW").Call(0, 32512)
	icon, _, _ := user32.NewProc("LoadIconW").Call(inst, 101)
	class := wide("CriaChatInstallWindow122")
	wc := wndclass{WndProc: wndProc, Instance: inst, Cursor: cursor, Icon: icon, Background: 6, ClassName: class}
	atom, _, _ := user32.NewProc("RegisterClassW").Call(uintptr(unsafe.Pointer(&wc)))
	if atom == 0 {
		return errors.New(setupText("Não foi possível criar a janela de instalação"))
	}
	cc := syscall.NewLazyDLL("comctl32.dll")
	ic := struct{ Size, Flags uint32 }{8, 0x20}
	cc.NewProc("InitCommonControlsEx").Call(uintptr(unsafe.Pointer(&ic)))
	create := user32.NewProc("CreateWindowExW")
	hwnd, _, _ := create.Call(0, uintptr(unsafe.Pointer(class)), ptr(setupText("Cria Chat Studio • Assistente de instalação")), 0x00CA0000, 0x80000000, 0x80000000, 680, 510, 0, 0, inst, 0)
	if hwnd == 0 {
		return errors.New(setupText("Falha ao abrir a janela de instalação"))
	}
	font, _, _ := syscall.NewLazyDLL("gdi32.dll").NewProc("GetStockObject").Call(17)
	child := func(cls, txt string, style, x, y, w, h, id uintptr) uintptr {
		r, _, _ := create.Call(0, ptr(cls), ptr(txt), style, x, y, w, h, hwnd, id, inst, 0)
		if r != 0 {
			sendMsg.Call(r, 0x30, font, 1)
		}
		return r
	}
	headerIcon := child("STATIC", "", 0x50000003, 24, 18, 48, 48, 0)
	sendMsg.Call(headerIcon, 0x0170, icon, 0)
	child("STATIC", setupText("Bem-vindo ao Cria Chat Studio"), 0x50000000, 84, 16, 560, 24, 0)
	child("STATIC", setupText("Leia as condições. Instalação ou atualização no seu usuário."), 0x50000000, 84, 46, 560, 22, 0)
	terms := setupText("CONDIÇÕES DE INSTALAÇÃO\r\n\r\n• O aplicativo executa localmente. A primeira instalação usa internet para obter Python, Node.js, Electron e bibliotecas de seus fornecedores.\r\n• Os dados dos seus clientes permanecem no computador por padrão. Integrações externas são opcionais e exigem configuração própria.\r\n• Os pacotes exportados são experimentais; valide antes de usar comercialmente.\r\n• As dependências mantêm suas próprias licenças. Esta confirmação autoriza a instalação; não substitui uma licença de distribuição do projeto.\r\n\r\nDestino: ") + destination
	termsHandle = child("EDIT", terms, 0x50a00844, 24, 78, 620, 190, 0)
	checkHandle = child("BUTTON", setupText("Li e aceito as condições de instalação."), 0x50010003, 24, 279, 620, 27, 101)
	statusHandle = child("STATIC", setupText("Aguardando sua autorização."), 0x50000000, 24, 318, 620, 36, 0)
	barHandle = child("msctls_progress32", "", 0x50000001, 24, 360, 550, 20, 0)
	percentHandle = child("STATIC", "0%", 0x50000002, 580, 357, 64, 25, 0)
	if barHandle == 0 {
		user32.NewProc("DestroyWindow").Call(hwnd)
		return errors.New(setupText("Não foi possível criar a barra de progresso"))
	}
	sendMsg.Call(barHandle, 0x406, 0, 100)
	startHandle = child("BUTTON", setupText("Instalar / atualizar"), 0x50010001, 408, 408, 130, 34, 102)
	cancelHandle = child("BUTTON", setupText("Cancelar"), 0x50010000, 544, 408, 100, 34, 103)
	user32.NewProc("EnableWindow").Call(startHandle, 0)
	result := make(chan error, 1)
	workStart = func() {
		go func() {
			e := work(func(s string, p int) {
				if p < 0 {
					p = 0
				}
				if p > 100 {
					p = 100
				}
				user32.NewProc("SetWindowTextW").Call(statusHandle, ptr(s))
				user32.NewProc("SetWindowTextW").Call(percentHandle, ptr(fmt.Sprintf("%d%%", p)))
				sendMsg.Call(barHandle, 0x402, uintptr(p), 0)
			})
			result <- e
			user32.NewProc("PostMessageW").Call(hwnd, 0x8001, 0, 0)
		}()
	}
	user32.NewProc("ShowWindow").Call(hwnd, 5)
	user32.NewProc("UpdateWindow").Call(hwnd)
	var m msg
	for {
		r, _, _ := user32.NewProc("GetMessageW").Call(uintptr(unsafe.Pointer(&m)), 0, 0, 0)
		if int32(r) <= 0 {
			break
		}
		user32.NewProc("TranslateMessage").Call(uintptr(unsafe.Pointer(&m)))
		user32.NewProc("DispatchMessageW").Call(uintptr(unsafe.Pointer(&m)))
	}
	if !started {
		return errCancelled
	}
	return <-result
}
