using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using BepInEx;
using UnityEngine;

namespace YandereZhNgui
{
    [BepInPlugin("local.yandere.zh.ngui", "YandereZhNgui", "1.0.0")]
    public class ZhNguiPlugin : BaseUnityPlugin
    {
        private readonly Dictionary<string, string> _dict = new Dictionary<string, string>();
        private readonly HashSet<string> _dumped = new HashSet<string>();
        private float _timer;
        private int _lastApplied = -1;
        private int _lastLabels = -1;
        private Type _tmpType;
        private PropertyInfo _tmpText;
        private StreamWriter _dump;

        private static string Decode(string s)
        {
            StringBuilder sb = new StringBuilder(s.Length);
            bool esc = false;
            for (int i = 0; i < s.Length; i++)
            {
                char c = s[i];
                if (esc)
                {
                    if (c == 'n') sb.Append('\n');
                    else if (c == 'r') sb.Append('\r');
                    else if (c == '\\') sb.Append('\\');
                    else { sb.Append('\\'); sb.Append(c); }
                    esc = false;
                }
                else if (c == '\\') esc = true;
                else sb.Append(c);
            }
            if (esc) sb.Append('\\');
            return sb.ToString().Replace("%3D", "=").Replace("%2F%2F", "//");
        }

        private static string Encode(string s)
        {
            return s.Replace("\\", "\\\\").Replace("\n", "\\n").Replace("\r", "\\r");
        }

        private void Awake()
        {
            string dir = Path.Combine(Paths.GameRootPath, "BepInEx", "Translation", "zh", "Text");
            try
            {
                if (Directory.Exists(dir))
                {
                    string[] files = Directory.GetFiles(dir, "*.txt");
                    Array.Sort(files, StringComparer.Ordinal);
                    for (int f = 0; f < files.Length; f++)
                    {
                        string fname = Path.GetFileName(files[f]);
                        if (fname.StartsWith("_Preprocessors") || fname.StartsWith("_Substitutions")) continue;
                        string[] lines = File.ReadAllLines(files[f], Encoding.UTF8);
                        for (int i = 0; i < lines.Length; i++)
                        {
                            string line = lines[i];
                            if (line.Length == 0 || line.StartsWith("//")) continue;
                            int p = line.IndexOf('=');
                            if (p <= 0 || p >= line.Length - 1) continue;
                            string k = Decode(line.Substring(0, p).Trim());
                            string v = Decode(line.Substring(p + 1).Trim());
                            if (k.Length > 0 && v.Length > 0 && !_dict.ContainsKey(k)) _dict.Add(k, v);
                        }
                    }
                }
                Logger.LogInfo("YandereZhNgui: loaded " + _dict.Count + " entries");
            }
            catch (Exception e)
            {
                Logger.LogError("YandereZhNgui: load failed: " + e);
            }
            try
            {
                string dumpPath = Path.Combine(Paths.GameRootPath, "BepInEx", "untranslated_dump.txt");
                _dump = new StreamWriter(new FileStream(dumpPath, FileMode.Append, FileAccess.Write, FileShare.Read), new UTF8Encoding(false));
                _dump.AutoFlush = true;
            }
            catch (Exception e)
            {
                Logger.LogError("YandereZhNgui: dump open failed: " + e);
            }
            _tmpType = Type.GetType("TMPro.TMP_Text, Unity.TextMeshPro");
            if (_tmpType != null) _tmpText = _tmpType.GetProperty("text");
            Logger.LogInfo("YandereZhNgui: TMP type = " + (_tmpType != null ? _tmpType.FullName : "null"));
        }

        private void Dump(string t)
        {
            if (_dump == null || t == null) return;
            string key = t.Trim();
            if (key.Length < 2) return;
            if (_dumped.Contains(key)) return;
            _dumped.Add(key);
            _dump.WriteLine(Encode(key));
        }

        private bool TryTranslate(string t, out string zh)
        {
            if (_dict.TryGetValue(t, out zh)) return true;
            if (_dict.TryGetValue(t.Trim(), out zh)) return true;
            return false;
        }

        private void Update()
        {
            _timer += Time.unscaledDeltaTime;
            if (_timer < 0.5f) return;
            _timer = 0f;
            if (_dict.Count == 0) return;

            int applied = 0;
            int labels = 0;
            UnityEngine.Object[] objs = Resources.FindObjectsOfTypeAll(typeof(UILabel));
            for (int i = 0; i < objs.Length; i++)
            {
                UILabel lbl = objs[i] as UILabel;
                if (lbl == null) continue;
                labels++;
                string t = lbl.text;
                if (string.IsNullOrEmpty(t)) continue;
                string zh;
                if (TryTranslate(t, out zh))
                {
                    lbl.text = zh;
                    applied++;
                }
                else
                {
                    Dump(t);
                }
            }

            if (_tmpType != null && _tmpText != null)
            {
                try
                {
                    UnityEngine.Object[] tmps = Resources.FindObjectsOfTypeAll(_tmpType);
                    for (int i = 0; i < tmps.Length; i++)
                    {
                        string t = _tmpText.GetValue(tmps[i], null) as string;
                        if (string.IsNullOrEmpty(t)) continue;
                        string zh;
                        if (TryTranslate(t, out zh))
                        {
                            _tmpText.SetValue(tmps[i], zh, null);
                            applied++;
                        }
                        else
                        {
                            Dump(t);
                        }
                    }
                }
                catch (Exception e)
                {
                    Logger.LogWarning("YandereZhNgui: tmp scan error: " + e.Message);
                }
            }

            if (applied != _lastApplied || labels != _lastLabels)
            {
                _lastApplied = applied;
                _lastLabels = labels;
                Logger.LogInfo("YandereZhNgui: labels=" + labels + " applied=" + applied + " dumped=" + _dumped.Count);
            }
        }
    }
}
