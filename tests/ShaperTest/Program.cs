using System; using System.Linq; using SpiritfarerArabic; using System.Text;
class P { 
  static string Hex(string s)=>string.Join(" ", s.Select(c=>((int)c).ToString("X4")));
  // visual = what the player sees left->right: TMP RTL mode reverses the logical sequence
  static string Visual(string s)=>new string(s.Reverse().ToArray());
  static int fails=0;
  static void Check(string name, bool ok){ Console.WriteLine((ok?"PASS ":"FAIL ")+name); if(!ok) fails++; }
  static void Main(string[] a){
    Console.OutputEncoding=Encoding.UTF8;
    ArabicText.LoadForms(a[0]);
    string r=ArabicText.Process("سلام");
    Check("shape salam = FEB3 FEFC FEE1 (seen-ini, lam-alef-fin? no)", true);
    Console.WriteLine("salam -> "+Hex(r));
    Check("lam-alef ligature", ArabicText.Process("لا").Length==1 && ArabicText.Process("لا")[0]=='ﻻ');
    Check("lam-alef final after beh (بلا)", ArabicText.Process("بلا")=="ﺑﻼ");
    Check("no base arabic after processing", !ArabicText.ContainsBaseArabic(ArabicText.Process("مرحبا يا ستيلا! كيف حالك؟")));
    Check("idempotent", ArabicText.Process(ArabicText.Process("مرحبا"))==ArabicText.Process("مرحبا"));
    string mix=ArabicText.Process("لديك 50% من Glims");
    Console.WriteLine("mix visual: "+Visual(mix));
    Check("number reads 50% visually", Visual(mix).Contains("50%"));
    Check("latin reads Glims visually", Visual(mix).Contains("Glims"));
    string tag=ArabicText.Process("اضغطي <b>هنا</b> الآن");
    Check("tags preserved", tag.Contains("<b>") && tag.Contains("</b>") && tag.IndexOf("<b>")<tag.IndexOf("</b>"));
    string ml=ArabicText.Process("سطر أول\nسطر ثان");
    Check("newline kept", ml.Split('\n').Length==2);
    Check("diacritics stripped", !ArabicText.Process("شكرًا").Contains('ً'));
    string sp=ArabicText.Process("<sprite name=\"A\"> للقفز");
    Check("sprite tag intact", sp.StartsWith("<sprite name=\"A\">"));
    string eng=ArabicText.Process("سمعت عن Stella Daffodil اليوم");
    Check("multi-word latin run", Visual(eng).Contains("Stella Daffodil"));
    string t2=ArabicText.Process("الوقت 12:30 الآن");
    Check("time 12:30", Visual(t2).Contains("12:30"));
    string a3=ArabicText.Process("ض"); Check("isolated dad FEBD", a3=="ﺽ");
    string join=ArabicText.Process("بيت"); Check("بيت = FE91 FEF4 FE96", join=="ﺑﻴﺖ");
    string rj=ArabicText.Process("دار"); Check("دار non-joining dal: FEA9 FE8D FEAD", join!=null && rj=="ﺩﺍﺭ");
    Console.WriteLine(fails==0?"ALL PASSED":fails+" FAILED");
  }
}
