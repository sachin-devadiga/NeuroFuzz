import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Activity, Shield, Zap, Terminal, AlertTriangle,
  Cpu, HardDrive, BarChart3, Settings, Upload,
  Database, Brain, Play, Square, ChevronRight,
  Search, Bell, HeartPulse, FileText, Lock, Code2,
  Microchip, Wifi, Flame, ChevronDown, CheckCircle2, Sparkles,
  RefreshCw, Sun, Moon
} from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import DicomModule from './DicomModule.jsx';
import EhrModule from './EhrModule.jsx';
import NeuroFuzzModule from './NeuroFuzzModule.jsx';
import ComplianceModule from './ComplianceModule.jsx';
import AiRemediationModule from './AiRemediationModule.jsx';
import SettingsModule from './SettingsModule.jsx';
import IntelligenceModule from './IntelligenceModule.jsx';

// ── Champagne/Forest color tokens ──────────────────────────────
const C = {
  champagne: '#f7e7ce',
  champagneDim: '#c9b99a',
  forest: '#3d7a53',
  forestBright: '#4e9e6a',
  danger: '#c0392b',
  warning: '#d4a017',
  background: '#0b0f0c',
  panel: '#121a14',
};

// ── Helper Components ──────────────────────────────────────────
const Badge = ({ children, color = 'champagne' }) => {
  const styles = {
    champagne: { bg: 'rgba(247,231,206,0.1)', text: C.champagne, border: 'rgba(247,231,206,0.2)' },
    warning: { bg: 'rgba(212,160,23,0.1)', text: C.warning, border: 'rgba(212,160,23,0.2)' },
    danger: { bg: 'rgba(192,57,43,0.1)', text: C.danger, border: 'rgba(192,57,43,0.2)' },
    forest: { bg: 'rgba(61,122,83,0.1)', text: C.forestBright, border: 'rgba(61,122,83,0.2)' },
  };
  const s = styles[color] || styles.champagne;
  return (
    <span className="px-2 py-0.5 rounded text-[10px] font-bold border uppercase tracking-wider"
      style={{ background: s.bg, color: s.text, borderColor: s.border }}>
      {children}
    </span>
  );
};

const SidebarItem = ({ icon: Icon, label, active, onClick }) => (
  <button onClick={onClick} className={`w-full flex items-center gap-3 px-6 py-3.5 transition-all relative group
    ${active ? 'text-white' : 'text-white/40 hover:text-white/70'}`}>
    {active && <motion.div layoutId="activeNav" className="absolute left-0 w-1 h-full bg-forestBright" style={{ background: C.forestBright }} />}
    <Icon size={18} className={active ? 'text-forestBright' : 'group-hover:text-white/60'} style={active ? { color: C.forestBright } : {}} />
    <span className="text-sm font-medium tracking-tight">{label}</span>
  </button>
);

const SeverityBadge = ({ s }) => {
  const col = s === 'Critical' ? 'danger' : s === 'High' ? 'warning' : 'champagne';
  return <Badge color={col}>{s}</Badge>;
};

// ── Main App ───────────────────────────────────────────────────
export default function App() {
  const [activeModule, setActiveModule] = useState('Dashboard');
  const [aiReport, setAiReport] = useState(null);
  const [allReports, setAllReports] = useState([]);
  const [latestCrash, setLatestCrash] = useState({});
  const [targetUrl, setTargetUrl] = useState('');
  const [theme, setTheme] = useState('dark');
  const [running, setRunning] = useState(false);
  const [stats, setStats] = useState({ executions: 0, paths: 0, crashes: 0, crashes_unique: 0, stability: 98.4, coverage: 0 });
  const [iotStats, setIotStats] = useState({ cpu: 0, mem: 0, crashes: 0 });
  const [loadingIot, setLoadingIot] = useState(false);
  const [iotFw, setIotFw] = useState(null);
  const [iotLogs, setIotLogs] = useState([]);
  const [iotFuzzing, setIotFuzzing] = useState(false);
  const [iotFileIdx, setIotFileIdx] = useState(0);
  const fileInputRef = useRef(null);
  const [logs, setLogs] = useState([]);
  const [chartData, setChartData] = useState([]);
  const [selectedReport, setSelectedReport] = useState(null);
  const ws = useRef(null);
  const termRef = useRef(null);

  useEffect(() => {
    fetch('http://127.0.0.1:8000/api/status')
      .then(r => r.json())
      .then(d => { setStats(d.stats); setLogs(d.logs); setRunning(d.running); })
      .catch(() => console.warn('Backend unreachable — status fetch failed'));

    let reconnectTimer = null;

    const connect = () => {
      const socket = new WebSocket('ws://127.0.0.1:8000/ws');
      ws.current = socket;

      socket.onmessage = (ev) => {
        const msg = JSON.parse(ev.data);
        if (msg.type === 'init') {
          setStats(msg.data.stats); setLogs(msg.data.logs); setRunning(msg.data.running);
        } else if (msg.type === 'update') {
          setStats(msg.stats);
          if (msg.log) setLogs(p => [...p.slice(-79), msg.log]);
          if (msg.latest_crash) setLatestCrash(msg.latest_crash);
          setChartData(p => [...p.slice(-19), { t: new Date().toLocaleTimeString('en',{hour12:false,hour:'2-digit',minute:'2-digit',second:'2-digit'}), v: msg.stats.execs_per_sec }]);
        }
      };

      socket.onclose = () => {
        reconnectTimer = setTimeout(connect, 3000);
      };

      socket.onerror = () => {
        socket.close();
      };
    };

    connect();

    return () => {
      clearTimeout(reconnectTimer);
      ws.current?.close();
    };
  }, []);

  useEffect(() => { termRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [logs]);

  const toggleFuzzing = () => {
    ws.current?.send(JSON.stringify({ action: running ? 'stop' : 'start', targetUrl }));
    setRunning(!running);
  };

  const toggleTheme = () => {
    if (theme === 'dark') {
      setTheme('light');
      document.body.classList.add('light-mode');
    } else {
      setTheme('dark');
      document.body.classList.remove('light-mode');
    }
  };

  const runAIAnalysis = async () => {
    try {
      const r = await fetch('http://127.0.0.1:8000/api/analyze');
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      setAiReport(await r.json());
    } catch (e) {
      console.error('AI analysis failed:', e);
    }
  };

  const runFullSweep = async () => {
    try {
      const r = await fetch('http://127.0.0.1:8000/api/analyze/all');
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const data = await r.json();
      setAllReports(data);
      setSelectedReport(data[0]);
    } catch (e) {
      console.error('Full sweep failed:', e);
    }
  };

  const uploadFirmware = async (e) => {
    const file = e.target.files?.[0];
    const fileName = file ? file.name : (iotFileIdx === 0 ? 'pacemaker_v3.2.1.bin' : 'insulin_pump_fw_2.0.bin');

    setIotFw(null);
    setLoadingIot(true);
    setIotLogs([`[${new Date().toLocaleTimeString()}] [INFO] AEGIS-IoT: Preparing analyzer for ${fileName}...`]);
    
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/iot/analyze?file_index=${iotFileIdx}`, { method: 'POST' });
      const data = await res.json();
      await new Promise(r => setTimeout(r, 2000));
      setIotFw({ ...data, filename: fileName });
      setIotLogs(p => [...p, `[${new Date().toLocaleTimeString()}] [INFO] AEGIS-IoT: Analysis complete. Found ${data.risky_functions.length} risky patterns.`]);
    } catch (e) {
      setIotLogs(p => [...p, `[${new Date().toLocaleTimeString()}] [ERROR] AEGIS-IoT: Analysis timeout.`]);
    } finally {
      setLoadingIot(false);
    }
  };

  const triggerUpload = () => fileInputRef.current?.click();

  const riskColor = (r) => r === 'Critical' ? C.danger : r === 'High' ? C.warning : C.champagneDim;

  // ── Dashboard Sub-component ──
  const Dashboard = () => (
    <div className="space-y-6">
      <div className="flex items-end justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight" style={{ color: C.champagne }}>Healthcare <span style={{ color: C.forestBright }}>Command</span></h2>
          <p className="text-sm text-white/30 mt-1 uppercase tracking-widest">Global Security Telemetry & Fuzzing Orchestration</p>
        </div>
        <div className="flex gap-4">
          <div className="text-right">
            <p className="text-[10px] text-white/30 uppercase font-bold tracking-widest">Active Threads</p>
            <p className="text-xl font-mono font-bold" style={{ color: C.champagne }}>64 / 128</p>
          </div>
          <div className="text-right">
            <p className="text-[10px] text-white/30 uppercase font-bold tracking-widest">AFL++ Instance</p>
            <p className="text-xl font-mono font-bold" style={{ color: C.forestBright }}>AF-V4.2c</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Executions', val: stats.executions.toLocaleString(), sub: 'Total Rounds', ic: Zap, col: C.champagne },
          { label: 'Unique Paths', val: stats.paths.toLocaleString(), sub: 'Code Coverage', ic: Activity, col: C.forestBright },
          { label: 'Crashes', val: stats.crashes_unique, sub: 'Unique Faults', ic: AlertTriangle, col: C.danger },
          { label: 'Stability', val: `${stats.stability}%`, sub: 'Target Health', ic: Shield, col: C.champagneDim }
        ].map(s => (
          <div key={s.label} className="glass-panel p-5 forest-border hover:border-white/20 transition-all">
            <div className="flex items-center justify-between mb-2">
              <s.ic size={18} style={{ color: s.col }} />
              <p className="text-[10px] font-bold uppercase tracking-widest text-white/20">{s.label}</p>
            </div>
            <p className="text-2xl font-mono font-black" style={{ color: s.col }}>{s.val}</p>
            <p className="text-[10px] text-white/30 mt-1 uppercase">{s.sub}</p>
          </div>
        ))}
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 glass-panel forest-border p-5">
          <div className="flex items-center gap-2 mb-4">
            <BarChart3 size={15} style={{ color: C.champagne }} />
            <span className="text-xs font-bold uppercase tracking-widest text-white/50">Fuzzing Throughput</span>
          </div>
          <div className="h-[220px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="grad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor={C.champagne} stopOpacity={0.2} />
                    <stop offset="95%" stopColor={C.champagne} stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
                <XAxis dataKey="t" stroke="rgba(255,255,255,0.4)" fontSize={10} tickLine={false} axisLine={true} />
                <YAxis stroke="rgba(255,255,255,0.4)" fontSize={10} tickLine={false} axisLine={true} />
                <Tooltip contentStyle={{ background: '#111a14', border: '1px solid rgba(247,231,206,0.15)', fontSize: 11, color: C.champagne }} />
                <Area type="monotone" dataKey="v" stroke={C.champagne} strokeWidth={1.5} fill="url(#grad)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="glass-panel forest-border p-6 h-80 overflow-y-auto">
          <h3 className="text-xs font-bold uppercase tracking-[0.2em] text-white/40 mb-4">Discovery Feed</h3>
          <div className="space-y-4">
            {logs.slice(-5).map((log, i) => (
              <div key={i} className="flex gap-3 items-start">
                <div className="w-1 h-8 rounded" style={{ background: C.forestBright }} />
                <div>
                  <p className="text-[11px] font-mono text-white/70">{log}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );

  const ReportCard = ({ report }) => (
    <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
      <div className="glass-panel forest-border p-5">
        <div className="flex items-start justify-between flex-wrap gap-3 mb-4">
          <div>
            <span className="text-[10px] font-mono text-white/30">{report.id} • {report.timestamp}</span>
            <h3 className="text-xl font-bold mt-1" style={{ color: C.champagne }}>{report.type}</h3>
            <p className="text-xs text-white/40 mt-1 font-mono">{report.cwe} — Target: {report.target}</p>
          </div>
          <div className="flex gap-2 flex-wrap">
            <SeverityBadge s={report.severity} />
            <Badge color="warning">Exploitability: {report.exploitability}</Badge>
          </div>
        </div>
        <div className="p-4 rounded-lg" style={{ background: 'rgba(0,0,0,0.3)', borderLeft: `3px solid ${C.champagne}` }}>
          <p className="text-[10px] text-white/40 uppercase mb-1.5">Root Cause</p>
          <p className="text-sm leading-relaxed text-white/80">{report.root_cause}</p>
        </div>
      </div>
      <div className="glass-panel forest-border p-5">
        <div className="flex items-center gap-2 mb-3">
          <Code2 size={15} style={{ color: C.danger }} />
          <span className="text-xs font-bold uppercase tracking-widest" style={{ color: C.danger }}>Exploitation Payload</span>
        </div>
        <p className="text-sm text-white/60 mb-3">{report.exploitation_explanation}</p>
        <div className="p-4 rounded-lg font-mono text-xs overflow-x-auto" style={{ background: '#060a07', border: '1px solid rgba(192,57,43,0.3)', color: '#e8a598', lineHeight: 1.7 }}>
          <pre className="whitespace-pre-wrap">{report.exploitation_payload}</pre>
        </div>
      </div>
    </motion.div>
  );

  const AIAnalysis = () => (
    <div className="space-y-6">
      <div className="flex items-end justify-between flex-wrap gap-4">
        <div>
          <h2 className="text-2xl font-bold" style={{ color: C.champagne }}>NeuroFuzz <span style={{ color: C.forestBright }}>AI Analyzer</span></h2>
          <p className="text-sm text-white/40 mt-1">Neural classification of medical software vulnerabilities</p>
        </div>
        <div className="flex gap-3">
          <button onClick={runAIAnalysis} className="px-5 py-2.5 rounded-lg text-sm font-bold transition-all" style={{ background: 'rgba(247,231,206,0.1)', color: C.champagne, border: `1px solid rgba(247,231,206,0.3)` }}>Analyze Latest Crash</button>
          <button onClick={runFullSweep} className="px-5 py-2.5 rounded-lg text-sm font-bold transition-all champagne-glow-btn">Full AI Sweep</button>
        </div>
      </div>
      {aiReport && !allReports.length && <ReportCard report={aiReport} />}
      {allReports.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="space-y-2">
            {allReports.map((r, i) => (
              <div key={i} onClick={() => setSelectedReport(r)} className="glass-panel forest-border p-3 cursor-pointer transition-all" style={{ borderColor: selectedReport?.id === r.id ? C.champagne : undefined }}>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs font-mono" style={{ color: C.champagneDim }}>{r.id}</span>
                  <SeverityBadge s={r.severity} />
                </div>
                <p className="text-sm font-semibold text-white/80">{r.type}</p>
              </div>
            ))}
          </div>
          <div className="lg:col-span-2">
            {selectedReport && <ReportCard report={selectedReport} />}
          </div>
        </div>
      )}
    </div>
  );

  const IoTFirmware = () => (
    <div className="space-y-6">
      <div className="flex items-end justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight" style={{ color: C.champagne }}>Medical IoT <span style={{ color: C.forestBright }}>Firmware Analyzer</span></h2>
          <p className="text-sm text-white/30 mt-1 uppercase tracking-widest">Static analysis and live fuzzing for embedded medical devices</p>
        </div>
      </div>
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="glass-panel forest-border p-6">
            <div className="flex gap-4 mb-6">
              {['Pacemaker v3.2.1', 'Insulin Pump v2.0'].map((p, i) => (
                <button key={i} onClick={() => setIotFileIdx(i)} className={`flex-1 py-3 px-4 rounded-xl border-2 transition-all font-bold text-sm ${iotFileIdx === i ? 'border-champagne bg-champagne/10 text-champagne' : 'border-white/5 bg-white/5 text-white/30 hover:border-white/10'}`}>{p}</button>
              ))}
            </div>
            <input type="file" ref={fileInputRef} className="hidden" onChange={uploadFirmware} accept=".bin,.hex,.elf,.img" />
            <button type="button" onClick={triggerUpload} disabled={loadingIot} className="w-full border-2 border-dashed rounded-xl p-6 text-center transition-all cursor-pointer hover:border-champagne/40" style={{ borderColor: 'rgba(247,231,206,0.15)', background: 'rgba(247,231,206,0.02)' }}>
              {loadingIot ? <RefreshCw size={28} className="mx-auto mb-2 animate-spin" style={{ color: C.champagne }} /> : <Upload size={28} className="mx-auto mb-2" style={{ color: 'rgba(247,231,206,0.3)' }} />}
              <p className="text-sm font-semibold" style={{ color: C.champagneDim }}>{loadingIot ? 'Analyzing Binary...' : 'Click to Load Firmware'}</p>
            </button>
          </div>
          {iotFw && (
            <div className="glass-panel forest-border p-5">
              <h3 className="text-xs font-bold uppercase mb-4 text-white/50">Risky Functions Detected</h3>
              <div className="space-y-2">
                {iotFw.risky_functions.map((fn, i) => (
                  <div key={i} className="flex items-start gap-3 p-3 rounded-lg" style={{ background: 'rgba(0,0,0,0.25)' }}>
                    <span className="font-mono font-bold text-sm" style={{ color: riskColor(fn.risk), minWidth: 80 }}>{fn.name}()</span>
                    <Badge color={fn.risk === 'Critical' ? 'danger' : 'warning'}>{fn.risk}</Badge>
                    <span className="text-xs text-white/50">{fn.detail}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex h-screen font-sans overflow-hidden" style={{ background: '#0b0f0c', color: '#fdf3e4' }}>
      <aside className="w-60 flex flex-col border-r" style={{ background: '#0e1610', borderColor: 'rgba(247,231,206,0.06)' }}>
        <div className="p-5 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ background: `linear-gradient(135deg, ${C.forest}, ${C.champagneDim})` }}>
            <Shield size={17} style={{ color: '#0b0f0c' }} />
          </div>
          <h1 className="font-bold tracking-tight text-lg" style={{ color: C.champagne }}>NEURO<span style={{ color: C.forestBright }}>FUZZ</span></h1>
        </div>
        <nav className="flex-1 mt-2">
          {[
            { icon: Activity,       label: 'Healthcare Command', id: 'Dashboard' },
            { icon: Database,       label: 'DICOM/HL7 Protocols', id: 'DICOM' },
            { icon: HeartPulse,     label: 'EHR API Defense',    id: 'EHR' },
            { icon: Brain,          label: 'NeuroFuzz AI',        id: 'AI' },
            { icon: Sparkles,       label: 'AI Remediation',      id: 'Remediation' },
            { icon: Zap,            label: 'NeuroIntel',          id: 'Intelligence' },
            { icon: FileText,       label: 'Compliance Audit',    id: 'Compliance' },
            { icon: Settings,       label: 'Engine Settings',     id: 'Settings' }
          ].map(({ icon, label, id }) => (
            <SidebarItem key={id} icon={icon} label={label} active={activeModule === id} onClick={() => setActiveModule(id)} />
          ))}
        </nav>
        <div className="p-4 border-t" style={{ borderColor: 'rgba(247,231,206,0.06)' }}>
          <div className="flex items-center gap-3 p-3 rounded-lg" style={{ background: 'rgba(247,231,206,0.04)' }}>
            <div className="w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold" style={{ background: `linear-gradient(135deg, ${C.forest}, ${C.champagneDim})`, color: '#0b0f0c' }}>AD</div>
            <div><p className="text-sm font-semibold" style={{ color: C.champagne }}>Admin User</p><p className="text-[10px] text-white/30">Security Analyst</p></div>
          </div>
        </div>
      </aside>

      <main className="flex-1 flex flex-col overflow-hidden">
        <header className="h-14 flex items-center justify-between px-7 border-b" style={{ borderColor: 'rgba(247,231,206,0.06)', background: 'rgba(14,22,16,0.7)', backdropFilter: 'blur(12px)' }}>
          <div className="relative w-80">
            <Wifi size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/20" />
            <input type="text" placeholder="Target REST API URL" value={targetUrl} onChange={(e) => setTargetUrl(e.target.value)} className="w-full bg-white/5 border border-white/8 rounded-full py-1.5 pl-9 pr-4 text-sm text-white/70 focus:outline-none" style={{ borderColor: 'rgba(247,231,206,0.1)' }} />
          </div>
          <div className="flex items-center gap-5">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full" style={{ background: running ? C.forestBright : 'rgba(255,255,255,0.2)' }} />
              <span className="text-[10px] font-mono text-white/40">{running ? 'SCANNING' : 'IDLE'}</span>
            </div>
            <button onClick={toggleTheme} className="text-white/30 hover:text-white/60"><Sun size={18} /></button>
            <button onClick={toggleFuzzing} className="flex items-center gap-2 px-5 py-2 rounded-full text-sm font-bold transition-all" style={running ? { background: 'rgba(192,57,43,0.15)', color: '#e74c3c', border: '1px solid rgba(192,57,43,0.4)' } : { background: `linear-gradient(135deg, ${C.champagne}, ${C.champagneDim})`, color: '#0b0f0c' }}>
              {running ? <><Square size={14} /> Stop Session</> : <><Play size={14} /> Start Fuzzing</>}
            </button>
          </div>
        </header>

        <div className="flex-1 overflow-y-auto p-7 custom-scrollbar">
          <AnimatePresence mode="wait">
            <motion.div key={activeModule} initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
              {activeModule === 'Dashboard' && <Dashboard />}
              {activeModule === 'DICOM' && <DicomModule />}
              {activeModule === 'EHR' && <EhrModule />}
              {activeModule === 'AI' && <AIAnalysis />}
              {activeModule === 'Remediation' && <AiRemediationModule />}
              {activeModule === 'Intelligence' && <IntelligenceModule />}
              {activeModule === 'Compliance' && <ComplianceModule />}
              {activeModule === 'Settings' && <SettingsModule />}
            </motion.div>
          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}
