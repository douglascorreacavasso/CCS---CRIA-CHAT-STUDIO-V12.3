using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
class CandidateLauncher {
  [STAThread] public static int Main(string[] args) {
    try {
      string root = AppDomain.CurrentDomain.BaseDirectory;
      string rt = Environment.GetEnvironmentVariable("CCS_CANDIDATE_RUNTIME");
      if (String.IsNullOrEmpty(rt)&&File.Exists(Path.Combine(root,"runtime","electron","electron.exe"))) rt=Path.Combine(root,"runtime");
      if (String.IsNullOrEmpty(rt)) rt = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Programs","CriaChatStudio","runtime-0.12.21-amd64");
      string electron = Path.Combine(rt,"electron","electron.exe");
      string main = Path.Combine(root,"desktop","source_main.cjs");
      if (!File.Exists(electron)||!File.Exists(main)||!File.Exists(Path.Combine(rt,"python","python.exe"))) throw new IOException("Runtime local do CCS ou fonte candidata ausente.");
      bool smoke = Array.IndexOf(args,"--smoke")>=0;
      string profile = Path.Combine(root,smoke?"desktop-smoke-edge-final":"desktop-profile-edge-final");
      string logs = Path.Combine(profile,"logs");
      Directory.CreateDirectory(logs);
      var p = new ProcessStartInfo(electron,"\"" + main + "\"");
      p.WorkingDirectory=root; p.UseShellExecute=false; p.CreateNoWindow=true;
      p.EnvironmentVariables["CRIA_CHAT_RUNTIME"]=rt;
      p.EnvironmentVariables["CRIA_CHAT_DATA"]=Path.Combine(profile,"dados_studio");
      p.EnvironmentVariables["CRIA_CHAT_LOGS"]=logs;
      string sibling = Path.Combine(root,"new-api");
      if(!File.Exists(Path.Combine(sibling,"server.py"))) sibling=Path.Combine(Directory.GetParent(root.TrimEnd(Path.DirectorySeparatorChar)).FullName,"NewAPI-R3-Health-20261224");
      if (String.IsNullOrEmpty(Environment.GetEnvironmentVariable("CCS_NEW_API_SOURCE"))&&File.Exists(Path.Combine(sibling,"server.py")))
          p.EnvironmentVariables["CCS_NEW_API_SOURCE"]=Path.Combine(sibling,"server.py");
      if (String.IsNullOrEmpty(Environment.GetEnvironmentVariable("CCS_NEW_API_N8N_SOURCE"))&&File.Exists(Path.Combine(sibling,"ccs_n8n.py")))
          p.EnvironmentVariables["CCS_NEW_API_N8N_SOURCE"]=Path.Combine(sibling,"ccs_n8n.py");
      p.EnvironmentVariables["CCS_R37_SMOKE"]=smoke?"1":"0";
      using (var child=Process.Start(p)) { child.WaitForExit(); return child.ExitCode; }
    } catch(Exception e) {
      if(Array.IndexOf(args,"--smoke")<0) MessageBox.Show(e.Message,"Cria Chat Studio - candidato");
      return 1;
    }
  }
}
