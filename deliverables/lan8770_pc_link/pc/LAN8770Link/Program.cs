using System;
using System.Windows.Forms;

namespace Lan8770Link
{
    internal static class Program
    {
        /// <summary>LAN8770Link.exe [포트A] [포트B] : 포트를 적으면 시작하면서 바로 연결한다.</summary>
        [STAThread]
        private static void Main(string[] args)
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm(args));
        }
    }
}
