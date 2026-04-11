import { useState, useRef, useEffect } from 'react';
import {
  BrainCircuit, LineChart, Eye, Scale, ArrowRight, CheckCircle2, FileSearch,
  AlertTriangle, Lightbulb, Mail, Phone, MapPin, PieChart, ArrowLeft, Lock,
  User, Building, Upload, FileText, X, ChevronRight, BarChart2, Activity,
  TrendingUp, TrendingDown, Info, Shield, Zap, AlertCircle, CheckCircle,
  Loader2, Download, RefreshCw, ChevronDown, ChevronUp
} from 'lucide-react';

const API = 'http://localhost:8000/api';

// ─────────────────────────────────────────────────────────────────
// SHARED LAYOUT PRIMITIVES
// ─────────────────────────────────────────────────────────────────
function Logo({ size = 'md' }) {
  const s = size === 'sm' ? { icon: 'h-5 w-5', p: 'p-2', name: 'text-xl', sub: 'text-[0.55rem]' }
                          : { icon: 'h-6 w-6', p: 'p-2.5', name: 'text-2xl', sub: 'text-[0.65rem]' };
  return (
    <div className="flex items-center gap-3">
      <div className={`bg-indigo-600 ${s.p} rounded-xl shadow-sm`}>
        <BrainCircuit className={`${s.icon} text-white`} />
      </div>
      <div className="flex flex-col">
        <span className={`${s.name} font-extrabold bg-clip-text text-transparent bg-gradient-to-r from-indigo-700 to-blue-600 leading-none`}>CredEX</span>
        <span className={`${s.sub} font-bold uppercase tracking-[0.2em] text-slate-400 mt-1`}>Credit Explained</span>
      </div>
    </div>
  );
}

function StepBar({ steps, current }) {
  return (
    <div className="flex items-center gap-0 w-full mb-8">
      {steps.map((s, i) => (
        <div key={i} className="flex items-center flex-1 last:flex-none">
          <div className={`flex items-center gap-2 shrink-0 ${i < current ? 'text-indigo-600' : i === current ? 'text-indigo-700' : 'text-slate-400'}`}>
            <div className={`h-7 w-7 rounded-full flex items-center justify-center text-xs font-bold border-2 transition-all
              ${i < current ? 'bg-indigo-600 border-indigo-600 text-white' : i === current ? 'bg-white border-indigo-600 text-indigo-700' : 'bg-white border-slate-200 text-slate-400'}`}>
              {i < current ? <CheckCircle className="h-4 w-4" /> : i + 1}
            </div>
            <span className="hidden sm:block text-xs font-semibold whitespace-nowrap">{s}</span>
          </div>
          {i < steps.length - 1 && (
            <div className={`h-0.5 flex-1 mx-2 transition-all ${i < current ? 'bg-indigo-500' : 'bg-slate-200'}`} />
          )}
        </div>
      ))}
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 1: LANDING
// ─────────────────────────────────────────────────────────────────
function LandingPage({ navigate }) {
  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-900 overflow-x-hidden">
      {/* Nav */}
      <nav className="fixed w-full bg-white/90 backdrop-blur-md z-50 border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-20 gap-4">
            <Logo />
            <div className="flex items-center gap-5 overflow-x-auto [&::-webkit-scrollbar]:hidden">
              <a href="#features" className="text-sm text-slate-600 hover:text-indigo-600 font-semibold transition-colors whitespace-nowrap">Features</a>
              <a href="#credit-risk" className="text-sm text-slate-600 hover:text-indigo-600 font-semibold transition-colors whitespace-nowrap">Credit Risk</a>
              <a href="#blackbox" className="text-sm text-slate-600 hover:text-indigo-600 font-semibold transition-colors whitespace-nowrap">Blackbox Problem</a>
              <a href="#xai" className="text-sm text-slate-600 hover:text-indigo-600 font-semibold transition-colors whitespace-nowrap">XAI</a>
              <div className="h-4 w-px bg-slate-200 shrink-0" />
              <button onClick={() => navigate('login')} className="text-sm text-indigo-600 font-bold hover:text-indigo-800 transition-colors whitespace-nowrap">Log In</button>
              <button onClick={() => navigate('register')} className="bg-indigo-600 text-white px-5 py-2 rounded-lg text-sm font-bold hover:bg-indigo-700 transition-all shadow-md shadow-indigo-200 whitespace-nowrap">Get Started</button>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section id="features" className="relative pt-40 pb-20 lg:pt-48 lg:pb-28 overflow-hidden bg-white">
        <div className="absolute top-0 right-0 -mr-20 -mt-20 w-96 h-96 rounded-full bg-indigo-400/10 blur-3xl pointer-events-none" />
        <div className="absolute bottom-0 left-0 -ml-20 -mb-20 w-80 h-80 rounded-full bg-blue-400/10 blur-3xl pointer-events-none" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div className="max-w-2xl">
              <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-indigo-50 border border-indigo-100 text-indigo-700 text-sm font-bold mb-6 shadow-sm">
                <span className="flex h-2 w-2 rounded-full bg-indigo-600 animate-pulse" />
                Demystifying AI in Finance
              </div>
              <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-slate-900 leading-[1.15] tracking-tight mb-6">
                Illuminating the logic behind{' '}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 to-blue-500">credit decisions.</span>
              </h1>
              <p className="text-lg sm:text-xl text-slate-600 mb-8 leading-relaxed font-medium">
                We add robust explainability to the decisions made by blackbox machine learning models in credit risk assessment. Approve more loans safely, ensure fairness, and maintain regulatory compliance.
              </p>
              <div className="flex flex-col sm:flex-row gap-4">
                <button onClick={() => navigate('register')} className="flex items-center justify-center gap-2 bg-indigo-600 text-white px-8 py-4 rounded-xl font-bold hover:bg-indigo-700 transition-all shadow-lg shadow-indigo-200">
                  Start Analyzing Loans <ArrowRight className="h-5 w-5" />
                </button>
                <a href="#credit-risk" className="flex items-center justify-center gap-2 border border-slate-200 text-slate-700 px-8 py-4 rounded-xl font-bold hover:bg-slate-50 transition-all">
                  See How It Works
                </a>
              </div>
            </div>

            {/* Hero Mockup */}
            <div className="relative mx-auto w-full max-w-lg lg:max-w-none">
              <div className="absolute inset-0 bg-gradient-to-tr from-indigo-500 to-blue-400 rounded-3xl transform rotate-3 scale-105 opacity-10 blur-xl" />
              <div className="relative bg-white border border-slate-200 rounded-2xl shadow-2xl overflow-hidden hover:-translate-y-1 transition-transform duration-500">
                <div className="bg-slate-50 border-b border-slate-100 px-6 py-4 flex justify-between items-center">
                  <div className="flex items-center gap-3">
                    <div className="h-10 w-10 rounded-full bg-indigo-100 flex items-center justify-center text-indigo-700 font-bold">KS</div>
                    <div><h3 className="font-bold text-slate-900">Kartik Sharma</h3><p className="text-xs text-slate-500 font-medium">App ID: #88492-AX</p></div>
                  </div>
                  <div className="bg-emerald-100 text-emerald-700 px-3 py-1 rounded-full text-xs font-bold">APPROVED</div>
                </div>
                <div className="px-6 py-6 border-b border-slate-100 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-bold text-slate-500 mb-1 uppercase tracking-wider">AI Risk Score</p>
                    <div className="flex items-baseline gap-2">
                      <span className="text-4xl font-extrabold text-slate-900">28</span>
                      <span className="text-sm text-emerald-600 font-bold">Low Risk</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className="text-xs text-slate-400 mb-1">Default Probability</p>
                    <p className="text-2xl font-extrabold text-emerald-600">12.4%</p>
                  </div>
                </div>
                <div className="px-6 py-6 bg-slate-50/80">
                  <p className="text-sm font-bold text-slate-900 flex items-center gap-2 mb-4">
                    <Lightbulb className="h-4 w-4 text-amber-500" /> Score Drivers (XAI)
                  </p>
                  {[
                    { label: 'Payment History', val: '+45', color: 'bg-emerald-500', w: '50%', pos: true },
                    { label: 'Credit Utilization', val: '+20', color: 'bg-emerald-500', w: '33%', pos: true },
                    { label: 'Recent Inquiries', val: '-15', color: 'bg-rose-500', w: '25%', pos: false },
                  ].map((r) => (
                    <div key={r.label} className="flex items-center text-sm font-medium mb-3">
                      <span className="w-36 text-slate-600 truncate">{r.label}</span>
                      <div className="flex-1 flex items-center">
                        <div className="w-full bg-slate-200 rounded-full h-2.5 mr-3 overflow-hidden">
                          <div className={`${r.color} h-full rounded-full ${r.pos ? 'ml-auto' : ''}`} style={{ width: r.w }} />
                        </div>
                        <span className={`w-10 text-right font-bold ${r.pos ? 'text-emerald-600' : 'text-rose-600'}`}>{r.val}</span>
                      </div>
                    </div>
                  ))}
                  <div className="mt-4 p-3 bg-indigo-50 border border-indigo-100 rounded-xl flex gap-3">
                    <Eye className="h-4 w-4 text-indigo-600 shrink-0 mt-0.5" />
                    <p className="text-xs text-indigo-900 leading-relaxed font-medium">Strong payment history over 5 years supports approval. Minor impact from recent inquiries.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-slate-50 border-t border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-14">
            <h2 className="text-3xl md:text-4xl font-extrabold text-slate-900 mb-4">How CredEX Works</h2>
            <p className="text-lg text-slate-600 max-w-2xl mx-auto">A full ML pipeline from raw documents to explainable credit decisions — in seconds.</p>
          </div>
          <div className="grid md:grid-cols-4 gap-8">
            {[
              { icon: Upload, step: '01', title: 'Upload Documents', desc: 'Submit loan application, pay stub, and credit bureau report as PDFs.', color: 'indigo' },
              { icon: FileSearch, step: '02', title: 'Feature Extraction', desc: 'AI automatically extracts 20+ financial features with confidence scoring.', color: 'blue' },
              { icon: BarChart2, step: '03', title: 'Risk Prediction', desc: 'XGBoost model predicts default probability with a calibrated threshold.', color: 'violet' },
              { icon: Eye, step: '04', title: 'XAI Explanations', desc: 'SHAP and LIME break down every decision factor into plain language.', color: 'emerald' },
            ].map((item) => (
              <div key={item.step} className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm hover:shadow-md transition-shadow">
                <div className={`h-12 w-12 rounded-xl bg-${item.color}-100 flex items-center justify-center mb-4`}>
                  <item.icon className={`h-6 w-6 text-${item.color}-600`} />
                </div>
                <span className={`text-xs font-bold text-${item.color}-600 uppercase tracking-widest`}>{item.step}</span>
                <h3 className="text-lg font-bold text-slate-900 mt-1 mb-2">{item.title}</h3>
                <p className="text-sm text-slate-500 leading-relaxed">{item.desc}</p>
              </div>
            ))}
          </div>
          <div className="text-center mt-10">
            <button onClick={() => navigate('register')} className="inline-flex items-center gap-2 bg-indigo-600 text-white px-8 py-4 rounded-xl font-bold hover:bg-indigo-700 transition-all shadow-lg shadow-indigo-200">
              Try the Pipeline <ArrowRight className="h-5 w-5" />
            </button>
          </div>
        </div>
      </section>

      {/* Credit Risk section */}
      <section id="credit-risk" className="py-24 bg-white border-t border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 gap-16 items-center">
            <div>
              <div className="h-14 w-14 bg-blue-100 rounded-2xl flex items-center justify-center mb-6 shadow-sm border border-blue-200">
                <LineChart className="h-7 w-7 text-blue-600" />
              </div>
              <h2 className="text-3xl md:text-4xl font-extrabold text-slate-900 mb-6">What is Credit Risk?</h2>
              <p className="text-lg text-slate-600 leading-relaxed mb-6 font-medium">Credit risk is the possibility of a loss resulting from a borrower's failure to repay a loan. Traditionally assessed using scorecards and linear models, today financial institutions use massive datasets and complex algorithms.</p>
              <p className="text-lg text-slate-600 leading-relaxed font-medium">However, as these models get smarter, they become vastly more complicated — introducing the critical "Blackbox" dilemma that CredEX solves.</p>
            </div>
            <div className="bg-white p-8 rounded-3xl shadow-lg border border-slate-100 relative">
              <div className="absolute -top-4 -right-4 bg-amber-100 text-amber-800 text-xs font-bold px-4 py-2 rounded-full shadow-sm border border-amber-200 flex items-center gap-1.5">
                <AlertTriangle className="h-4 w-4" /> High Stakes
              </div>
              <h3 className="text-xl font-bold mb-4 border-b border-slate-100 pb-4">The Evolution of Risk Assessment</h3>
              <ul className="space-y-6 mt-6">
                {[
                  { era: '1980s', title: 'Human Judgment & Simple Rules', desc: 'Easily understood, but prone to bias and inaccurate at scale.', highlight: false },
                  { era: '2000s', title: 'Logistic Regression Scorecards', desc: 'Transparent and regulated, but unable to capture non-linear behaviors.', highlight: false },
                  { era: 'Today', title: 'Machine Learning (XGBoost, NNs)', desc: 'Highly accurate and scalable, but introduces the critical "Blackbox" dilemma.', highlight: true },
                ].map((row) => (
                  <li key={row.era} className="flex gap-4">
                    <div className={`mt-1 p-2 rounded-lg text-xs font-bold whitespace-nowrap ${row.highlight ? 'bg-indigo-100 text-indigo-700 border border-indigo-200 shadow-sm' : 'bg-slate-100 text-slate-500'}`}>{row.era}</div>
                    <div>
                      <strong className={`block mb-1 ${row.highlight ? 'text-indigo-900' : 'text-slate-900'}`}>{row.title}</strong>
                      <span className={`text-sm ${row.highlight ? 'text-indigo-700 font-medium' : 'text-slate-500'}`}>{row.desc}</span>
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* Blackbox Problem */}
      <section id="blackbox" className="py-24 bg-slate-900 text-white relative overflow-hidden">
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-indigo-900/30 rounded-full blur-[120px] pointer-events-none" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="text-center max-w-3xl mx-auto mb-16">
            <div className="mx-auto h-16 w-16 bg-slate-800 rounded-2xl flex items-center justify-center mb-6 shadow-2xl border border-slate-700">
              <AlertTriangle className="h-8 w-8 text-rose-500" />
            </div>
            <h2 className="text-3xl md:text-5xl font-extrabold mb-6">The Blackbox Problem</h2>
            <p className="text-xl text-slate-400 leading-relaxed">Modern ML models are incredibly accurate, but completely opaque. When an algorithm denies a loan, even its creators often cannot explain exactly <span className="text-white font-bold italic">why</span>.</p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            {[
              { icon: Scale, color: 'text-rose-400', title: 'Regulatory Compliance', desc: 'Laws like the FCRA and ECOA require lenders to provide specific Adverse Action notices. Blackbox models risk massive compliance fines.' },
              { icon: BrainCircuit, color: 'text-amber-400', title: 'Hidden Bias', desc: 'Without transparency, algorithms can silently inherit historical biases based on race, gender, or zip code, leading to unethical lending.' },
              { icon: LineChart, color: 'text-blue-400', title: 'Lack of Trust', desc: 'Loan officers cannot confidently defend automated decisions. If a model\'s logic cannot be audited, institutional adoption fails.' },
            ].map((card) => (
              <div key={card.title} className="bg-slate-800/50 backdrop-blur-sm p-8 rounded-3xl border border-slate-700 hover:bg-slate-800 transition-colors">
                <card.icon className={`h-8 w-8 ${card.color} mb-5`} />
                <h3 className="text-xl font-bold mb-3">{card.title}</h3>
                <p className="text-slate-400 text-sm leading-relaxed">{card.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* XAI Section */}
      <section id="xai" className="py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="mb-16">
            <h2 className="text-3xl md:text-5xl font-extrabold text-slate-900 mb-6 flex items-center gap-4">
              <Lightbulb className="h-10 w-10 text-indigo-600" /> Explainable AI (XAI)
            </h2>
            <p className="text-xl text-slate-600 max-w-3xl leading-relaxed font-medium">CredEX utilizes industry-leading mathematical frameworks to dissect complex ML predictions, making them completely understandable to humans.</p>
          </div>
          <div className="grid lg:grid-cols-2 gap-12">
            {[
              { icon: PieChart, color: 'indigo', name: 'SHAP', full: 'SHapley Additive exPlanations', desc: 'Rooted in cooperative game theory, SHAP computes the exact marginal contribution of each feature to a specific prediction.', points: ['Global & Local Consistency: Ensures explanations make sense for both a single applicant and across your entire portfolio.', 'Fair Credit Attribution: Distributes the "credit" (or blame) for a score fairly among all factors like utilization and history.'] },
              { icon: FileSearch, color: 'emerald', name: 'LIME', full: 'Local Interpretable Model-agnostic Explanations', desc: 'LIME works by tweaking the applicant\'s data and observing how the model\'s prediction changes, building a simple surrogate model.', points: ['Highly Intuitive: Generates simple linear explanations that are easy for non-technical loan officers to understand.', 'Model Agnostic: Works seamlessly whether your backend is a Random Forest, Neural Network, or ensemble method.'] },
            ].map((card) => (
              <div key={card.name} className={`bg-slate-50 rounded-3xl p-10 border border-slate-200 shadow-sm relative overflow-hidden group hover:shadow-xl transition-all duration-300`}>
                <div className={`absolute top-0 right-0 w-32 h-32 bg-${card.color}-100 rounded-bl-full -mr-16 -mt-16 group-hover:scale-110 transition-transform`} />
                <div className="flex items-center gap-4 mb-6 relative">
                  <div className={`bg-${card.color}-600 text-white p-3 rounded-xl shadow-md`}>
                    <card.icon className="h-6 w-6" />
                  </div>
                  <h3 className="text-2xl font-bold text-slate-900">{card.name}</h3>
                </div>
                <p className={`text-sm font-bold text-${card.color}-600 mb-4 uppercase tracking-widest relative`}>{card.full}</p>
                <p className="text-slate-600 leading-relaxed mb-6 font-medium relative">{card.desc}</p>
                <ul className="space-y-3 relative text-sm text-slate-700">
                  {card.points.map((pt, i) => (
                    <li key={i} className="flex items-start gap-2">
                      <CheckCircle2 className={`h-5 w-5 text-${card.color}-500 shrink-0`} />
                      <span><strong>{pt.split(':')[0]}:</strong>{pt.split(':')[1]}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 bg-gradient-to-br from-indigo-700 to-blue-800 relative overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <svg className="h-full w-full" xmlns="http://www.w3.org/2000/svg">
            <defs><pattern id="grid2" width="60" height="60" patternUnits="userSpaceOnUse"><circle cx="30" cy="30" r="1.5" fill="white" /><path d="M30 0V60M0 30H60" stroke="white" strokeWidth="0.5" strokeDasharray="4 4" fill="none" /></pattern></defs>
            <rect width="100%" height="100%" fill="url(#grid2)" />
          </svg>
        </div>
        <div className="max-w-4xl mx-auto px-4 text-center relative z-10">
          <h2 className="text-4xl md:text-5xl font-extrabold text-white mb-6 tracking-tight">Unlock the "Why" Behind Every Decision.</h2>
          <p className="text-indigo-100 text-lg md:text-xl mb-10 max-w-2xl mx-auto font-medium">Stop sacrificing transparency for accuracy. Empower your teams with the precise reasons behind every credit decision.</p>
          <button onClick={() => navigate('register')} className="bg-white text-indigo-700 px-8 py-4 rounded-xl font-bold text-lg hover:bg-indigo-50 transition-colors shadow-2xl hover:-translate-y-1 duration-200">
            Get Started — It's Free
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer id="contact" className="bg-slate-950 border-t border-slate-800 pt-20 pb-10 text-slate-300">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-12 gap-12 lg:gap-8 mb-16">
            <div className="lg:col-span-4">
              <div className="flex items-center gap-3 mb-6">
                <div className="bg-indigo-600 p-2 rounded-xl"><BrainCircuit className="h-6 w-6 text-white" /></div>
                <div><span className="text-2xl font-extrabold text-white leading-none block">CredEX</span><span className="text-[0.65rem] font-bold uppercase tracking-[0.2em] text-slate-500 mt-1 block">Credit Explained</span></div>
              </div>
              <h4 className="text-white font-bold mb-3 uppercase tracking-wider text-sm">About Us</h4>
              <p className="text-slate-400 text-sm leading-relaxed font-medium pe-4">We are a team of computer science students dedicated to making artificial intelligence transparent, ethical, and accessible for financial institutions worldwide.</p>
            </div>
            <div className="lg:col-span-2 lg:col-start-6">
              <h4 className="text-white font-bold mb-6 uppercase tracking-wider text-sm">Platform</h4>
              <ul className="space-y-4 text-sm font-medium">
                {['Features', 'Credit Risk', 'Blackbox Problem', 'XAI Solutions'].map(l => <li key={l}><a href="#" className="hover:text-indigo-400 transition-colors">{l}</a></li>)}
              </ul>
            </div>
            <div className="lg:col-span-2">
              <h4 className="text-white font-bold mb-6 uppercase tracking-wider text-sm">Resources</h4>
              <ul className="space-y-4 text-sm font-medium">
                {['Documentation', 'Case Studies', 'Research Papers', 'API Reference'].map(l => <li key={l}><a href="#" className="hover:text-indigo-400 transition-colors">{l}</a></li>)}
              </ul>
            </div>
            <div className="lg:col-span-3">
              <h4 className="text-white font-bold mb-6 uppercase tracking-wider text-sm">Contact Details</h4>
              <ul className="space-y-4 text-sm font-medium">
                <li className="flex items-start gap-3"><Mail className="h-5 w-5 text-indigo-500 shrink-0 mt-0.5" /><a href="mailto:kash9284@gmail.com" className="hover:text-white">kash9284@gmail.com</a></li>
                <li className="flex items-start gap-3"><Phone className="h-5 w-5 text-indigo-500 shrink-0 mt-0.5" /><a href="tel:9810109671" className="hover:text-white">9810109671</a></li>
                <li className="flex items-start gap-3"><MapPin className="h-5 w-5 text-indigo-500 shrink-0 mt-0.5" /><span>SRM IST NCR Campus<br />Modinagar, UP 201204</span></li>
              </ul>
            </div>
          </div>
          <div className="pt-8 border-t border-slate-800 flex flex-col md:flex-row justify-between items-center gap-4">
            <p className="text-sm font-medium text-slate-500">© {new Date().getFullYear()} CredEX Inc. All rights reserved.</p>
            <div className="flex gap-6 text-sm font-medium text-slate-500">
              <a href="#" className="hover:text-slate-300">Privacy Policy</a>
              <a href="#" className="hover:text-slate-300">Terms of Service</a>
              <a href="#" className="hover:text-slate-300">Security</a>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 2: REGISTER
// ─────────────────────────────────────────────────────────────────
function RegisterPage({ navigate }) {
  const [form, setForm] = useState({ name: '', company: '', email: '', password: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true); setError('');
    try {
      const res = await fetch(`${API}/auth/register`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form)
      });
      if (!res.ok) throw new Error((await res.json()).detail || 'Registration failed');
      navigate('login');
    } catch (err) {
      setError(err.message || "Registration failed due to a server error.");
    } finally { setLoading(false); }
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8 relative overflow-hidden">
      <div className="absolute top-0 left-0 -ml-20 -mt-20 w-96 h-96 rounded-full bg-indigo-400/10 blur-3xl pointer-events-none" />
      <div className="absolute bottom-0 right-0 -mr-20 -mb-20 w-80 h-80 rounded-full bg-emerald-400/10 blur-3xl pointer-events-none" />
      <div className="sm:mx-auto sm:w-full sm:max-w-md relative z-10">
        <button onClick={() => navigate('landing')} className="flex items-center gap-2 text-sm font-bold text-slate-500 hover:text-indigo-600 transition-colors mb-6"><ArrowLeft className="h-4 w-4" /> Back to Home</button>
        <div className="mb-6"><Logo /></div>
        <h2 className="text-3xl font-extrabold text-slate-900 tracking-tight mb-2">Create an account</h2>
        <p className="text-sm text-slate-600 font-medium mb-8">Start demystifying credit decisions today.</p>
      </div>
      <div className="sm:mx-auto sm:w-full sm:max-w-md relative z-10">
        <div className="bg-white py-8 px-4 shadow-xl shadow-slate-200/50 border border-slate-100 sm:rounded-2xl sm:px-10">
          <form className="space-y-5" onSubmit={handleSubmit}>
            {[
              { id: 'name', label: 'Full Name', icon: User, type: 'text', placeholder: 'Jane Doe' },
              { id: 'company', label: 'Company Name', icon: Building, type: 'text', placeholder: 'Acme Financial' },
              { id: 'email', label: 'Work Email', icon: Mail, type: 'email', placeholder: 'jane@acme.com' },
              { id: 'password', label: 'Password', icon: Lock, type: 'password', placeholder: 'Create a strong password' },
            ].map((f) => (
              <div key={f.id}>
                <label className="block text-sm font-bold text-slate-700">{f.label}</label>
                <div className="mt-1.5 relative rounded-md shadow-sm">
                  <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none"><f.icon className="h-5 w-5 text-slate-400" /></div>
                  <input id={f.id} type={f.type} required placeholder={f.placeholder} value={form[f.id]} onChange={e => setForm(p => ({ ...p, [f.id]: e.target.value }))}
                    className="block w-full pl-10 pr-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-indigo-600 focus:border-indigo-600 sm:text-sm font-medium outline-none" />
                </div>
              </div>
            ))}
            {error && <p className="text-sm text-rose-600 font-medium">{error}</p>}
            <div className="pt-2">
              <button type="submit" disabled={loading} className="w-full flex justify-center items-center gap-2 py-2.5 px-4 rounded-lg shadow-md shadow-indigo-200 text-sm font-bold text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 transition-all">
                {loading && <Loader2 className="h-4 w-4 animate-spin" />} Create Account
              </button>
            </div>
          </form>
          <div className="mt-6 text-center text-sm">
            <span className="text-slate-600 font-medium">Already have an account? </span>
            <button onClick={() => navigate('login')} className="font-bold text-indigo-600 hover:text-indigo-500">Sign in</button>
          </div>
        </div>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 3: LOGIN
// ─────────────────────────────────────────────────────────────────
function LoginPage({ navigate, onLogin }) {
  const [form, setForm] = useState({ email: '', password: '' });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true); setError('');
    try {
      const res = await fetch(`${API}/auth/login`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(form)
      });
      if (!res.ok) throw new Error((await res.json()).detail || 'Login failed');
      const data = await res.json();
      localStorage.setItem('auth_token', data.access_token);
      localStorage.setItem('user_email', data.email);
      onLogin();
      navigate('upload');
    } catch (err) {
      setError(err.message);
    } finally { setLoading(false); }
  }

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8 relative overflow-hidden">
      <div className="absolute top-0 right-0 -mr-20 -mt-20 w-96 h-96 rounded-full bg-indigo-400/10 blur-3xl pointer-events-none" />
      <div className="absolute bottom-0 left-0 -ml-20 -mb-20 w-80 h-80 rounded-full bg-blue-400/10 blur-3xl pointer-events-none" />
      <div className="sm:mx-auto sm:w-full sm:max-w-md relative z-10">
        <button onClick={() => navigate('landing')} className="flex items-center gap-2 text-sm font-bold text-slate-500 hover:text-indigo-600 transition-colors mb-8"><ArrowLeft className="h-4 w-4" /> Back to Home</button>
        <div className="mb-8"><Logo /></div>
        <h2 className="text-3xl font-extrabold text-slate-900 tracking-tight mb-2">Sign in to your account</h2>
        <p className="text-sm text-slate-600 font-medium mb-8">Securely access your explainable AI dashboard.</p>
      </div>
      <div className="sm:mx-auto sm:w-full sm:max-w-md relative z-10">
        <div className="bg-white py-8 px-4 shadow-xl shadow-slate-200/50 border border-slate-100 sm:rounded-2xl sm:px-10">
          <form className="space-y-6" onSubmit={handleSubmit}>
            <div>
              <label className="block text-sm font-bold text-slate-700">Work Email</label>
              <div className="mt-2 relative"><div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none"><Mail className="h-5 w-5 text-slate-400" /></div>
                <input type="email" required placeholder="you@company.com" value={form.email} onChange={e => setForm(p => ({ ...p, email: e.target.value }))}
                  className="block w-full pl-10 pr-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-indigo-600 focus:border-indigo-600 sm:text-sm font-medium outline-none" />
              </div>
            </div>
            <div>
              <label className="block text-sm font-bold text-slate-700">Password</label>
              <div className="mt-2 relative"><div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none"><Lock className="h-5 w-5 text-slate-400" /></div>
                <input type="password" required placeholder="••••••••" value={form.password} onChange={e => setForm(p => ({ ...p, password: e.target.value }))}
                  className="block w-full pl-10 pr-3 py-2.5 border border-slate-200 rounded-lg focus:ring-2 focus:ring-indigo-600 focus:border-indigo-600 sm:text-sm font-medium outline-none" />
              </div>
            </div>
            <div className="flex items-center justify-between">
              <label className="flex items-center gap-2 text-sm text-slate-600 font-bold cursor-pointer"><input type="checkbox" className="h-4 w-4 text-indigo-600 border-slate-300 rounded" /> Remember me</label>
              <a href="#" className="text-sm font-bold text-indigo-600 hover:text-indigo-500">Forgot password?</a>
            </div>
            {error && <p className="text-sm text-rose-600 font-medium">{error}</p>}
            <button type="submit" disabled={loading} className="w-full flex justify-center items-center gap-2 py-2.5 px-4 rounded-lg shadow-md shadow-indigo-200 text-sm font-bold text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 transition-all">
              {loading && <Loader2 className="h-4 w-4 animate-spin" />} Sign in
            </button>
          </form>
          <div className="mt-6 text-center text-sm">
            <span className="text-slate-600 font-medium">Don't have an account? </span>
            <button onClick={() => navigate('register')} className="font-bold text-indigo-600 hover:text-indigo-500">Sign up</button>
          </div>
          <div className="mt-8"><div className="relative"><div className="absolute inset-0 flex items-center"><div className="w-full border-t border-slate-200" /></div><div className="relative flex justify-center text-sm"><span className="px-2 bg-white text-slate-500 font-medium">Or continue with</span></div></div>
            <div className="mt-6 grid grid-cols-2 gap-3">
              <a href="#" className="w-full inline-flex justify-center items-center gap-2 py-2.5 px-4 border border-slate-200 rounded-lg shadow-sm bg-white text-sm font-bold text-slate-600 hover:bg-slate-50 transition-colors">
                <svg className="w-5 h-5" viewBox="0 0 21 21"><path d="m0 0h10v10h-10z" fill="#f25022" /><path d="m11 0h10v10h-10z" fill="#7fba00" /><path d="m0 11h10v10h-10z" fill="#00a4ef" /><path d="m11 11h10v10h-10z" fill="#ffb900" /></svg> Microsoft
              </a>
              <a href="#" className="w-full inline-flex justify-center items-center gap-2 py-2.5 px-4 border border-slate-200 rounded-lg shadow-sm bg-white text-sm font-bold text-slate-600 hover:bg-slate-50 transition-colors">
                <svg className="w-5 h-5" viewBox="0 0 24 24"><path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4" /><path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853" /><path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05" /><path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335" /></svg> Google
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 4: DOCUMENT UPLOAD
// ─────────────────────────────────────────────────────────────────
function UploadPage({ navigate, setExtractionData }) {
  const [files, setFiles] = useState({ loan_application: null, pay_stub: null, credit_bureau: null });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [demoLoading, setDemoLoading] = useState(false);
  const refs = { loan_application: useRef(), pay_stub: useRef(), credit_bureau: useRef() };

  const docs = [
    { key: 'loan_application', label: 'Loan Application', icon: FileText, desc: 'The completed loan application form', color: 'indigo' },
    { key: 'pay_stub', label: 'Pay Stub / Salary Slip', icon: FileText, desc: 'Recent payslip or salary certificate', color: 'blue' },
    { key: 'credit_bureau', label: 'Credit Bureau Report', icon: FileText, desc: 'Official credit report from bureau', color: 'violet' },
  ];

  function handleFile(key, file) {
    if (file && !file.name.toLowerCase().endsWith('.pdf')) { setError(`${key}: Only PDF files are accepted.`); return; }
    setError('');
    setFiles(p => ({ ...p, [key]: file }));
  }

  async function handleUpload() {
    if (!files.loan_application || !files.pay_stub || !files.credit_bureau) { setError('Please upload all three documents.'); return; }
    setLoading(true); setError('');
    try {
      const fd = new FormData();
      fd.append('loan_application', files.loan_application);
      fd.append('pay_stub', files.pay_stub);
      fd.append('credit_bureau', files.credit_bureau);
      const res = await fetch(`${API}/upload`, { 
        method: 'POST', 
        headers: { 'Authorization': `Bearer ${localStorage.getItem('auth_token')}` },
        body: fd 
      });
      if (res.status === 401) {
        localStorage.removeItem('auth_token');
        return navigate('login');
      }
      if (!res.ok) throw new Error((await res.json()).detail || 'Upload failed');
      const data = await res.json();
      setExtractionData(data);
      navigate('features');
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  }

  async function handleDemo() {
    setDemoLoading(true); setError('');
    try {
      const res = await fetch(`${API}/demo`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ row_index: Math.floor(Math.random() * 500) }) });
      if (!res.ok) throw new Error((await res.json()).detail || 'Demo failed');
      const data = await res.json();
      setExtractionData({ ...data.extraction, _prediction: data.prediction, _explanation: data.explanation });
      navigate('features');
    } catch (err) { setError(err.message); }
    finally { setDemoLoading(false); }
  }

  return (
    <DashboardShell navigate={navigate} step={0}>
      <div className="max-w-3xl mx-auto">
        <StepBar steps={['Upload Docs', 'Extracted Features', 'Prediction', 'Explanations']} current={0} />
        <div className="mb-8">
          <h1 className="text-2xl font-extrabold text-slate-900 mb-2">Upload Loan Documents</h1>
          <p className="text-slate-600">Upload the three required PDF documents. Our AI will extract features and assess credit risk.</p>
        </div>

        <div className="space-y-4 mb-6">
          {docs.map((doc) => (
            <div key={doc.key} onClick={() => !files[doc.key] && refs[doc.key].current.click()}
              className={`border-2 rounded-2xl p-5 flex items-center gap-4 transition-all cursor-pointer
                ${files[doc.key] ? 'border-emerald-300 bg-emerald-50' : 'border-dashed border-slate-200 hover:border-indigo-300 hover:bg-indigo-50/30'}`}
              onDrop={e => { e.preventDefault(); handleFile(doc.key, e.dataTransfer.files[0]); }}
              onDragOver={e => e.preventDefault()}>
              <input ref={refs[doc.key]} type="file" accept=".pdf" className="hidden" onChange={e => handleFile(doc.key, e.target.files[0])} />
              <div className={`h-12 w-12 rounded-xl flex items-center justify-center shrink-0 ${files[doc.key] ? 'bg-emerald-100' : `bg-${doc.color}-100`}`}>
                {files[doc.key] ? <CheckCircle2 className="h-6 w-6 text-emerald-600" /> : <doc.icon className={`h-6 w-6 text-${doc.color}-600`} />}
              </div>
              <div className="flex-1 min-w-0">
                <p className="font-bold text-slate-900">{doc.label}</p>
                <p className="text-sm text-slate-500">{files[doc.key] ? files[doc.key].name : doc.desc}</p>
              </div>
              <div className="shrink-0">
                {files[doc.key] ? (
                  <button onClick={e => { e.stopPropagation(); setFiles(p => ({ ...p, [doc.key]: null })); }} className="p-1 rounded-full hover:bg-slate-200 transition-colors">
                    <X className="h-5 w-5 text-slate-400" />
                  </button>
                ) : (
                  <div className="flex items-center gap-1 text-sm font-medium text-indigo-600">
                    <Upload className="h-4 w-4" /> Upload
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>

        {error && (
          <div className="mb-4 p-4 bg-rose-50 border border-rose-200 rounded-xl flex items-center gap-3">
            <AlertCircle className="h-5 w-5 text-rose-500 shrink-0" />
            <p className="text-sm text-rose-700 font-medium">{error}</p>
          </div>
        )}

        <div className="flex gap-3">
          <button onClick={handleUpload} disabled={loading || !files.loan_application || !files.pay_stub || !files.credit_bureau}
            className="flex-1 flex items-center justify-center gap-2 py-3 px-6 rounded-xl font-bold text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-md shadow-indigo-200">
            {loading ? <><Loader2 className="h-5 w-5 animate-spin" /> Extracting Features...</> : <><Zap className="h-5 w-5" /> Extract Features</>}
          </button>
          <button onClick={handleDemo} disabled={demoLoading}
            className="flex items-center justify-center gap-2 py-3 px-6 rounded-xl font-bold text-indigo-700 bg-indigo-50 border border-indigo-200 hover:bg-indigo-100 disabled:opacity-50 transition-all">
            {demoLoading ? <><Loader2 className="h-5 w-5 animate-spin" /> Loading...</> : <><Activity className="h-5 w-5" /> Run Demo</>}
          </button>
        </div>

        <div className="mt-6 p-4 bg-amber-50 border border-amber-200 rounded-xl flex items-start gap-3">
          <Info className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
          <p className="text-sm text-amber-800 font-medium">All uploaded documents are processed securely and never stored. PDFs are deleted after feature extraction.</p>
        </div>
      </div>
    </DashboardShell>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 5: EXTRACTED FEATURES
// ─────────────────────────────────────────────────────────────────
function FeaturesPage({ navigate, extractionData, setPredictionData }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [expanded, setExpanded] = useState(false);

  if (!extractionData) return <div className="p-12 text-center"><p>No extraction data. <button onClick={() => navigate('upload')} className="text-indigo-600 font-bold">Go back</button></p></div>;

  const { features, field_details, confidence_report, missing_features, warnings, ready_for_inference, _prediction, _explanation } = extractionData;

  const fmt = (key, val) => {
    if (val === null || val === undefined) return 'N/A';
    if (typeof val === 'number') return ['loan_amnt', 'annual_inc', 'revol_bal'].includes(key) ? `$${val.toLocaleString()}` : ['revol_util', 'int_rate'].includes(key) ? `${val}%` : val.toString();
    return String(val);
  };

  const confColor = (c) => c >= 0.85 ? 'text-emerald-600 bg-emerald-50' : c >= 0.6 ? 'text-amber-600 bg-amber-50' : 'text-rose-600 bg-rose-50';
  const confLabel = (c) => c >= 0.85 ? 'High' : c >= 0.6 ? 'Med' : 'Low';

  async function handlePredict() {
    // If demo data already has prediction, skip API call
    if (_prediction) {
      setPredictionData({ ..._prediction, _explanation });
      navigate('prediction');
      return;
    }
    setLoading(true); setError('');
    try {
      const exactFeatures = {
        loan_amnt: Number(features.loan_amnt || 0),
        term: String(features.term || '').trim(),
        emp_length: String(features.emp_length || '').trim(),
        home_ownership: String(features.home_ownership || '').trim(),
        annual_inc: Number(features.annual_inc || 0),
        purpose: String(features.purpose || '').trim(),
        addr_state: String(features.addr_state || '').trim(),
        dti: Number(features.dti || 0),
        delinq_2yrs: Number(features.delinq_2yrs || 0),
        inq_last_6mths: Number(features.inq_last_6mths || 0),
        revol_util: Number(features.revol_util || 0),
        total_acc: Number(features.total_acc || 0)
      };
      const res = await fetch(`${API}/predict`, {
        method: 'POST', 
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
        },
        body: JSON.stringify({ features: exactFeatures })
      });
      if (res.status === 401) {
        localStorage.removeItem('auth_token');
        return navigate('login');
      }
      if (!res.ok) throw new Error((await res.json()).detail || 'Prediction failed');
      setPredictionData(await res.json());
      navigate('prediction');
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  }

  const primaryFeatures = [
    { key: 'loan_amnt', label: 'Loan Amount', icon: '💰' },
    { key: 'int_rate', label: 'Interest Rate', icon: '📈' },
    { key: 'annual_inc', label: 'Annual Income', icon: '💼' },
    { key: 'dti', label: 'Debt-to-Income', icon: '⚖️' },
    { key: 'revol_util', label: 'Revolving Utilization', icon: '🔄' },
    { key: 'delinq_2yrs', label: 'Delinquencies (2yr)', icon: '⚠️' },
    { key: 'inq_last_6mths', label: 'Inquiries (6mo)', icon: '🔍' },
    { key: 'open_acc', label: 'Open Accounts', icon: '📂' },
    { key: 'total_acc', label: 'Total Accounts', icon: '📊' },
    { key: 'pub_rec', label: 'Public Records', icon: '📋' },
    { key: 'revol_bal', label: 'Revolving Balance', icon: '💳' },
    { key: 'emp_length', label: 'Employment Length', icon: '👔' },
  ];

  return (
    <DashboardShell navigate={navigate} step={1}>
      <div className="max-w-4xl mx-auto">
        <StepBar steps={['Upload Docs', 'Extracted Features', 'Prediction', 'Explanations']} current={1} />
        <div className="flex items-start justify-between mb-8">
          <div>
            <h1 className="text-2xl font-extrabold text-slate-900 mb-2">Extracted Features</h1>
            <p className="text-slate-600">AI-extracted financial features from the uploaded documents.</p>
          </div>
          <div className={`px-3 py-1.5 rounded-full text-xs font-bold flex items-center gap-1.5 ${ready_for_inference ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'}`}>
            {ready_for_inference ? <CheckCircle className="h-4 w-4" /> : <AlertCircle className="h-4 w-4" />}
            {ready_for_inference ? 'Ready for Inference' : 'Needs Review'}
          </div>
        </div>

        {/* Confidence overview */}
        {confidence_report && (
          <div className="grid grid-cols-3 gap-4 mb-6">
            {[
              { label: 'Avg Confidence', val: `${Math.round((Object.values(confidence_report).reduce((a, b) => a + b, 0) / (Object.keys(confidence_report).length || 1)) * 100)}%`, color: 'indigo' },
              { label: 'Missing Features', val: (missing_features || []).length, color: 'amber' },
              { label: 'Warnings', val: (warnings || []).length, color: 'rose' },
            ].map((stat) => (
              <div key={stat.label} className={`bg-${stat.color}-50 border border-${stat.color}-100 rounded-xl p-4 text-center`}>
                <p className={`text-2xl font-extrabold text-${stat.color}-700`}>{stat.val}</p>
                <p className={`text-xs font-bold text-${stat.color}-600 mt-1`}>{stat.label}</p>
              </div>
            ))}
          </div>
        )}

        {/* Warnings */}
        {warnings && warnings.length > 0 && (
          <div className="mb-6 p-4 bg-amber-50 border border-amber-200 rounded-xl">
            <p className="text-sm font-bold text-amber-800 mb-2 flex items-center gap-2"><AlertTriangle className="h-4 w-4" /> Extraction Warnings</p>
            <ul className="space-y-1">{warnings.map((w, i) => <li key={i} className="text-sm text-amber-700">{w}</li>)}</ul>
          </div>
        )}

        {/* Primary features grid */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-4">
          <div className="px-6 py-4 border-b border-slate-100 flex justify-between items-center">
            <h2 className="font-bold text-slate-900">Key Financial Features</h2>
            <span className="text-xs text-slate-500 font-medium">{primaryFeatures.filter(f => features && features[f.key] !== undefined).length} / {primaryFeatures.length} extracted</span>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 divide-x divide-y divide-slate-100">
            {primaryFeatures.map((f) => {
              const detail = field_details?.find(d => d.feature === f.key);
              const val = features?.[f.key];
              return (
                <div key={f.key} className="p-4 hover:bg-slate-50 transition-colors">
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs text-slate-500 font-medium flex items-center gap-1">{f.icon} {f.label}</span>
                    {detail && <span className={`text-xs px-1.5 py-0.5 rounded font-bold ${confColor(detail.confidence)}`}>{confLabel(detail.confidence)}</span>}
                  </div>
                  <p className={`text-lg font-bold ${val === undefined || val === null ? 'text-slate-300' : 'text-slate-900'}`}>
                    {fmt(f.key, val)}
                  </p>
                  {detail?.source_doc && <p className="text-xs text-slate-400 mt-0.5">{detail.source_doc}</p>}
                </div>
              );
            })}
          </div>
        </div>

        {/* All features expandable */}
        {features && (
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-6">
            <button onClick={() => setExpanded(p => !p)} className="w-full px-6 py-4 flex justify-between items-center hover:bg-slate-50 transition-colors">
              <h2 className="font-bold text-slate-900">All Extracted Features ({Object.keys(features).length})</h2>
              {expanded ? <ChevronUp className="h-5 w-5 text-slate-400" /> : <ChevronDown className="h-5 w-5 text-slate-400" />}
            </button>
            {expanded && (
              <div className="border-t border-slate-100">
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead><tr className="bg-slate-50 border-b border-slate-100"><th className="px-4 py-2 text-left text-xs font-bold text-slate-500 uppercase">Feature</th><th className="px-4 py-2 text-left text-xs font-bold text-slate-500 uppercase">Value</th><th className="px-4 py-2 text-left text-xs font-bold text-slate-500 uppercase">Source</th><th className="px-4 py-2 text-left text-xs font-bold text-slate-500 uppercase">Confidence</th></tr></thead>
                    <tbody className="divide-y divide-slate-50">
                      {Object.entries(features).map(([k, v]) => {
                        const d = field_details?.find(fd => fd.feature === k);
                        return (
                          <tr key={k} className="hover:bg-slate-50/50">
                            <td className="px-4 py-2 font-medium text-slate-700">{k}</td>
                            <td className="px-4 py-2 text-slate-900 font-semibold">{fmt(k, v)}</td>
                            <td className="px-4 py-2 text-slate-400">{d?.source_doc || '—'}</td>
                            <td className="px-4 py-2">{d ? <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${confColor(d.confidence)}`}>{(d.confidence * 100).toFixed(0)}%</span> : '—'}</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}

        {error && <div className="mb-4 p-4 bg-rose-50 border border-rose-200 rounded-xl flex items-center gap-3"><AlertCircle className="h-5 w-5 text-rose-500 shrink-0" /><p className="text-sm text-rose-700 font-medium">{error}</p></div>}

        <div className="flex gap-3">
          <button onClick={() => navigate('upload')} className="flex items-center gap-2 py-3 px-6 rounded-xl font-bold text-slate-700 bg-white border border-slate-200 hover:bg-slate-50 transition-all">
            <ArrowLeft className="h-5 w-5" /> Back
          </button>
          <button onClick={handlePredict} disabled={loading || !ready_for_inference}
            className="flex-1 flex items-center justify-center gap-2 py-3 px-6 rounded-xl font-bold text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-md shadow-indigo-200">
            {loading ? <><Loader2 className="h-5 w-5 animate-spin" /> Running Model...</> : <><BarChart2 className="h-5 w-5" /> Run Credit Risk Model</>}
          </button>
        </div>
      </div>
    </DashboardShell>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 6: PREDICTION OUTPUT
// ─────────────────────────────────────────────────────────────────
function PredictionPage({ navigate, predictionData, extractionData, setExplanationData }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  if (!predictionData) return <div className="p-12 text-center"><p>No prediction data. <button onClick={() => navigate('upload')} className="text-indigo-600 font-bold">Go back</button></p></div>;

  const { probability, risk_band, threshold, risk_score, verdict } = predictionData;
  const isHigh = risk_band === 'HIGH';
  const pct = Math.round(probability * 100);

  async function handleExplain() {
    if (predictionData._explanation) { setExplanationData(predictionData._explanation); navigate('explanations'); return; }
    setLoading(true); setError('');
    try {
      const exactFeatures = {
        loan_amnt: Number(extractionData.features.loan_amnt || 0),
        term: String(extractionData.features.term || '').trim(),
        emp_length: String(extractionData.features.emp_length || '').trim(),
        home_ownership: String(extractionData.features.home_ownership || '').trim(),
        annual_inc: Number(extractionData.features.annual_inc || 0),
        purpose: String(extractionData.features.purpose || '').trim(),
        addr_state: String(extractionData.features.addr_state || '').trim(),
        dti: Number(extractionData.features.dti || 0),
        delinq_2yrs: Number(extractionData.features.delinq_2yrs || 0),
        inq_last_6mths: Number(extractionData.features.inq_last_6mths || 0),
        revol_util: Number(extractionData.features.revol_util || 0),
        total_acc: Number(extractionData.features.total_acc || 0)
      };
      const res = await fetch(`${API}/explain`, {
        method: 'POST', 
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
        },
        body: JSON.stringify({ features: exactFeatures })
      });
      if (res.status === 401) {
        localStorage.removeItem('auth_token');
        return navigate('login');
      }
      if (!res.ok) throw new Error((await res.json()).detail || 'Explanation failed');
      const data = await res.json();
      setExplanationData(data);
      
      try {
        await fetch(`${API}/history/save`, {
          method: 'POST',
          headers: { 
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${localStorage.getItem('auth_token')}`
          },
          body: JSON.stringify({ 
            features: exactFeatures, 
            prediction: data.prediction, 
            explanation: { ...data, applicant_name: extractionData?.applicant_name } 
          })
        });
      } catch (e) {
        console.error("Failed to save history", e);
      }
      
      navigate('explanations');
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  }

  return (
    <DashboardShell navigate={navigate} step={2}>
      <div className="max-w-2xl mx-auto">
        <StepBar steps={['Upload Docs', 'Extracted Features', 'Prediction', 'Explanations']} current={2} />
        <h1 className="text-2xl font-extrabold text-slate-900 mb-2">Prediction Output</h1>
        <p className="text-slate-600 mb-8">Credit risk assessment result from the XGBoost model.</p>

        {/* Main verdict card */}
        <div className={`rounded-3xl p-8 mb-6 border-2 ${isHigh ? 'bg-rose-50 border-rose-200' : 'bg-emerald-50 border-emerald-200'}`}>
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-4">
              <div className={`h-16 w-16 rounded-2xl flex items-center justify-center shadow-lg ${isHigh ? 'bg-rose-500' : 'bg-emerald-500'}`}>
                {isHigh ? <AlertTriangle className="h-8 w-8 text-white" /> : <Shield className="h-8 w-8 text-white" />}
              </div>
              <div>
                <p className={`text-xs font-bold uppercase tracking-widest mb-1 ${isHigh ? 'text-rose-500' : 'text-emerald-500'}`}>Risk Band</p>
                <p className={`text-3xl font-extrabold ${isHigh ? 'text-rose-700' : 'text-emerald-700'}`}>{risk_band} RISK</p>
              </div>
            </div>
            <div className="text-right">
              <p className="text-xs text-slate-500 font-medium mb-1">Risk Score</p>
              <p className={`text-5xl font-extrabold ${isHigh ? 'text-rose-700' : 'text-emerald-700'}`}>{risk_score}</p>
            </div>
          </div>

          {/* Probability gauge */}
          <div className="mb-6">
            <div className="flex justify-between text-sm font-bold mb-2">
              <span className="text-slate-600">Default Probability</span>
              <span className={isHigh ? 'text-rose-700' : 'text-emerald-700'}>{pct}%</span>
            </div>
            <div className="w-full bg-white rounded-full h-4 shadow-inner border border-slate-100 overflow-hidden">
              <div className={`h-full rounded-full transition-all duration-1000 ${isHigh ? 'bg-rose-500' : pct >= 25 ? 'bg-amber-500' : 'bg-emerald-500'}`} style={{ width: `${pct}%` }} />
            </div>
            <div className="flex justify-between text-xs text-slate-400 mt-1">
              <span>0%</span>
              <span className="text-slate-500">Threshold: {Math.round(threshold * 100)}%</span>
              <span>100%</span>
            </div>
          </div>

          <div className={`p-4 rounded-xl border ${isHigh ? 'bg-rose-100/50 border-rose-200' : 'bg-emerald-100/50 border-emerald-200'}`}>
            <p className={`text-sm font-bold ${isHigh ? 'text-rose-800' : 'text-emerald-800'}`}>{verdict}</p>
          </div>
        </div>

        {/* Stats row */}
        <div className="grid grid-cols-3 gap-4 mb-6">
          {[
            { label: 'Default Probability', val: `${pct}%`, sub: 'Model output' },
            { label: 'Decision Threshold', val: `${Math.round(threshold * 100)}%`, sub: 'Calibrated cutoff' },
            { label: 'Risk Score', val: risk_score, sub: '0–100 scale' },
          ].map((s) => (
            <div key={s.label} className="bg-white rounded-xl border border-slate-200 p-4 text-center shadow-sm">
              <p className="text-2xl font-extrabold text-slate-900">{s.val}</p>
              <p className="text-xs font-bold text-slate-700 mt-1">{s.label}</p>
              <p className="text-xs text-slate-400">{s.sub}</p>
            </div>
          ))}
        </div>

        {/* Model info */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 mb-6 shadow-sm">
          <h3 className="font-bold text-slate-900 mb-3 flex items-center gap-2"><Info className="h-5 w-5 text-indigo-500" /> Model Information</h3>
          <div className="grid grid-cols-2 gap-4 text-sm">
            {[
              { label: 'Model Type', val: 'XGBoost Classifier' },
              { label: 'Feature Engineering', val: 'loan_to_income, inq_pressure, has_delinq, high_revol_util' },
              { label: 'Threshold Type', val: 'Calibrated (F1-optimal)' },
              { label: 'Decision', val: `${isHigh ? 'DECLINE' : 'APPROVE'} — ${risk_band}` },
            ].map(r => (
              <div key={r.label}>
                <p className="text-slate-500 font-medium">{r.label}</p>
                <p className="text-slate-900 font-bold">{r.val}</p>
              </div>
            ))}
          </div>
        </div>

        {error && <div className="mb-4 p-4 bg-rose-50 border border-rose-200 rounded-xl flex items-center gap-3"><AlertCircle className="h-5 w-5 text-rose-500 shrink-0" /><p className="text-sm text-rose-700 font-medium">{error}</p></div>}

        <div className="flex gap-3">
          <button onClick={() => navigate('features')} className="flex items-center gap-2 py-3 px-6 rounded-xl font-bold text-slate-700 bg-white border border-slate-200 hover:bg-slate-50 transition-all">
            <ArrowLeft className="h-5 w-5" /> Back
          </button>
          <button onClick={handleExplain} disabled={loading}
            className="flex-1 flex items-center justify-center gap-2 py-3 px-6 rounded-xl font-bold text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 transition-all shadow-md shadow-indigo-200">
            {loading ? <><Loader2 className="h-5 w-5 animate-spin" /> Generating...</> : <><Eye className="h-5 w-5" /> Generate XAI Explanations</>}
          </button>
        </div>
      </div>
    </DashboardShell>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 7: LIME & SHAP EXPLANATIONS
// ─────────────────────────────────────────────────────────────────
function ExplanationsPage({ navigate, explanationData, predictionData }) {
  if (!explanationData) return <div className="p-12 text-center"><p>No explanation data. <button onClick={() => navigate('upload')} className="text-indigo-600 font-bold">Go back</button></p></div>;

  const { shap, lime, summary, counterfactual } = explanationData;
  const waterfall = shap?.waterfall || [];
  const baseValue = shap?.base_value || 0;
  const limeWeights = lime?.lime_weights || [];
  
  const maxAbsContrib = waterfall.length ? Math.max(...waterfall.map(c => Math.abs(c.shap_value || 0))) : 1;

  return (
    <DashboardShell navigate={navigate} step={3}>
      <div className="max-w-4xl mx-auto">
        <StepBar steps={['Upload Docs', 'Extracted Features', 'Prediction', 'Explanations']} current={3} />
        <div className="flex items-start justify-between mb-8">
          <div>
            <h1 className="text-2xl font-extrabold text-slate-900 mb-2">XAI Explanations</h1>
            <p className="text-slate-600">SHAP and LIME explanations showing why the model made this decision.</p>
          </div>
          {predictionData && (
            <div className={`px-3 py-1.5 rounded-full text-xs font-bold ${predictionData.risk_band === 'HIGH' ? 'bg-rose-100 text-rose-700' : 'bg-emerald-100 text-emerald-700'}`}>
              {predictionData.risk_band} RISK — {Math.round(predictionData.probability * 100)}%
            </div>
          )}
        </div>

        {/* Base probability */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 mb-6 shadow-sm">
          <p className="text-sm text-slate-500 font-medium mb-1">Base (Population Average) Default Probability</p>
          <div className="flex items-baseline gap-3">
            <p className="text-3xl font-extrabold text-slate-900">{Math.round(baseValue * 100)}%</p>
            {shap?.prediction && <p className="text-sm text-slate-500">→ Model predicted <strong>{Math.round(shap.prediction * 100)}%</strong> for this applicant</p>}
          </div>
        </div>

        {/* SHAP Section */}
        <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-6">
          <div className="px-6 py-4 border-b border-slate-100 flex items-center gap-3">
            <div className="h-9 w-9 bg-indigo-100 rounded-xl flex items-center justify-center"><PieChart className="h-5 w-5 text-indigo-600" /></div>
            <div>
              <h2 className="font-bold text-slate-900">SHAP — Feature Contributions</h2>
              <p className="text-xs text-slate-500">SHapley Additive exPlanations — exact marginal contribution of each feature</p>
            </div>
          </div>

          {waterfall.length > 0 ? (
            <div className="p-6 space-y-3">
              <div className="flex justify-between text-xs text-slate-400 font-bold mb-2 uppercase"><span>Feature</span><span>Base Value: {(baseValue * 100).toFixed(1)}%</span></div>
              {waterfall.map((c, i) => {
                const sv = c.shap_value || 0;
                const isRisk = c.direction === 'risk';
                const barWidth = `${Math.abs(sv) / maxAbsContrib * 100}%`;
                return (
                  <div key={i} className="flex items-center gap-3">
                    <span className="w-36 text-sm text-slate-600 font-medium truncate text-right shrink-0">{c.feature}</span>
                    <div className="flex-1 flex items-center gap-2">
                      <div className="flex-1 h-6 bg-slate-100 rounded-full overflow-hidden relative">
                        <div className={`h-full rounded-full absolute ${isRisk ? 'right-1/2 bg-rose-400' : 'left-1/2 bg-emerald-400'}`} style={{ width: barWidth }} />
                        <div className="absolute left-1/2 top-0 h-full w-0.5 bg-slate-300" />
                      </div>
                      <span className={`text-xs font-bold w-16 text-right ${isRisk ? 'text-rose-600' : 'text-emerald-600'}`}>
                        {sv > 0 ? '+' : ''}{sv.toFixed(3)}
                      </span>
                    </div>
                  </div>
                );
              })}
              <div className="mt-2 text-right text-xs font-bold text-slate-600">Final Prediction: {((shap?.prediction || 0) * 100).toFixed(1)}%</div>
              <div className="pt-3 border-t border-slate-100 flex justify-between text-xs text-slate-400 font-medium px-1">
                <span className="flex items-center gap-1"><TrendingDown className="h-3 w-3 text-emerald-500" /> &larr; Reduces risk (safe)</span>
                <span className="flex items-center gap-1">Increases risk (risky) &rarr; <TrendingUp className="h-3 w-3 text-rose-500" /></span>
              </div>
            </div>
          ) : (
            <div className="p-6 grid md:grid-cols-2 gap-6">
              {summary?.top_risk_factors?.length > 0 && (
                <div>
                  <h3 className="text-sm font-bold text-rose-600 mb-3 flex items-center gap-2"><TrendingUp className="h-4 w-4" /> Top Risk Factors</h3>
                  <div className="space-y-2">
                    {summary.top_risk_factors.map((text, i) => (
                      <div key={i} className="flex items-center bg-rose-50 rounded-xl px-4 py-2.5 border border-rose-100">
                        <span className="text-sm font-medium text-rose-800">{text}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {summary?.top_safe_factors?.length > 0 && (
                <div>
                  <h3 className="text-sm font-bold text-emerald-600 mb-3 flex items-center gap-2"><TrendingDown className="h-4 w-4" /> Top Safe Factors</h3>
                  <div className="space-y-2">
                    {summary.top_safe_factors.map((text, i) => (
                      <div key={i} className="flex items-center bg-emerald-50 rounded-xl px-4 py-2.5 border border-emerald-100">
                        <span className="text-sm font-medium text-emerald-800">{text}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* LIME Section */}
        {limeWeights.length > 0 && (
          <div className="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden mb-6">
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="h-9 w-9 bg-emerald-100 rounded-xl flex items-center justify-center"><FileSearch className="h-5 w-5 text-emerald-600" /></div>
                <div>
                  <h2 className="font-bold text-slate-900">LIME — Local Surrogate Model</h2>
                  <p className="text-xs text-slate-500">Local Interpretable Model-agnostic Explanations — local linear approximation</p>
                </div>
              </div>
              {lime?.local_r2 && <div className="text-sm font-bold text-slate-500 bg-slate-100 px-3 py-1 rounded-full">Local model fit: {Math.round(lime.local_r2 * 100)}%</div>}
            </div>
            <div className="p-6 space-y-3">
              {limeWeights.slice(0, 8).map((lw, i) => {
                const w = lw.weight || 0;
                const isRisk = lw.direction === 'risk';
                const maxW = Math.max(...limeWeights.map(x => Math.abs(x.weight || 0)));
                return (
                  <div key={i} className="flex items-center gap-3">
                    <span className="w-44 text-sm text-slate-600 font-medium truncate text-right shrink-0">{lw.condition || lw.feature}</span>
                    <div className="flex-1 flex items-center gap-2">
                      <div className="flex-1 h-6 bg-slate-100 rounded-full overflow-hidden relative">
                        <div className={`h-full rounded-full absolute ${isRisk ? 'right-1/2 bg-rose-400' : 'left-1/2 bg-emerald-400'}`} style={{ width: `${(Math.abs(w) / maxW) * 100}%` }} />
                        <div className="absolute left-1/2 top-0 h-full w-0.5 bg-slate-300" />
                      </div>
                      <span className={`text-xs font-bold w-16 text-right ${isRisk ? 'text-rose-600' : 'text-emerald-600'}`}>
                        {w > 0 ? '+' : ''}{w.toFixed(4)}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Counterfactual */}
        {counterfactual && (
          <div className="bg-indigo-50 rounded-2xl border border-indigo-200 shadow-sm p-6 mb-6">
            <h2 className="font-bold text-indigo-900 mb-3 flex items-center gap-2"><Lightbulb className="h-5 w-5 text-indigo-600" /> Counterfactual Explanation</h2>
            <p className="text-sm text-indigo-800 font-medium mb-4">What would need to change for a different decision?</p>
            {typeof counterfactual === 'object' && !Array.isArray(counterfactual) ? (
              <div className="grid sm:grid-cols-2 gap-3">
                {Object.entries(counterfactual).map(([k, v]) => (
                  <div key={k} className="bg-white rounded-xl p-3 border border-indigo-100 flex items-center justify-between">
                    <span className="text-sm font-medium text-slate-600">{k}</span>
                    <span className="text-sm font-bold text-indigo-700">{typeof v === 'number' ? v.toFixed(2) : String(v)}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-indigo-700 font-medium">{String(counterfactual)}</p>
            )}
          </div>
        )}

        {/* Legend */}
        <div className="bg-slate-50 rounded-2xl border border-slate-200 p-5 mb-6">
          <h3 className="font-bold text-slate-900 mb-3 flex items-center gap-2"><Info className="h-5 w-5 text-slate-500" /> Reading These Explanations</h3>
          <div className="grid md:grid-cols-2 gap-4 text-sm">
            <div className="flex items-start gap-2"><div className="h-3 w-8 bg-rose-400 rounded-full shrink-0 mt-1.5" /><p className="text-slate-600"><strong className="text-slate-800">Positive SHAP / LIME weight:</strong> This feature pushes probability higher — increases default risk.</p></div>
            <div className="flex items-start gap-2"><div className="h-3 w-8 bg-emerald-400 rounded-full shrink-0 mt-1.5" /><p className="text-slate-600"><strong className="text-slate-800">Negative SHAP / LIME weight:</strong> This feature reduces probability — works in the applicant's favor.</p></div>
          </div>
        </div>

        <div className="flex gap-3 flex-wrap">
          <button onClick={() => navigate('prediction')} className="flex items-center gap-2 py-3 px-6 rounded-xl font-bold text-slate-700 bg-white border border-slate-200 hover:bg-slate-50 transition-all">
            <ArrowLeft className="h-5 w-5" /> Back
          </button>
          <button onClick={() => navigate('upload')} className="flex items-center gap-2 py-3 px-6 rounded-xl font-bold text-indigo-700 bg-indigo-50 border border-indigo-200 hover:bg-indigo-100 transition-all">
            <RefreshCw className="h-5 w-5" /> Analyze New Application
          </button>
          <button onClick={() => window.print()} className="flex items-center gap-2 py-3 px-6 rounded-xl font-bold text-slate-700 bg-white border border-slate-200 hover:bg-slate-50 transition-all ml-auto">
            <Download className="h-5 w-5" /> Export Report
          </button>
        </div>
      </div>
    </DashboardShell>
  );
}

// ─────────────────────────────────────────────────────────────────
// DASHBOARD SHELL (wrapper for authenticated pages)
// ─────────────────────────────────────────────────────────────────
function DashboardShell({ children, navigate, step }) {
  const navItems = [
    { label: 'Upload', page: 'upload', step: 0, icon: Upload },
    { label: 'Features', page: 'features', step: 1, icon: FileSearch },
    { label: 'Prediction', page: 'prediction', step: 2, icon: BarChart2 },
    { label: 'Explanations', page: 'explanations', step: 3, icon: Eye },
    { label: 'Previous Explanations', page: 'history', step: 4, icon: FileText },
  ];
  const userEmail = localStorage.getItem('user_email');
  return (
    <div className="min-h-screen bg-slate-50">
      {/* Top nav */}
      <div className="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <Logo size="sm" />
            <div className="flex items-center gap-1">
              {navItems.map((item) => (
                <button key={item.page} onClick={() => navigate(item.page)}
                  className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-semibold transition-colors ${step === item.step ? 'bg-indigo-50 text-indigo-700' : 'text-slate-500 hover:text-slate-700 hover:bg-slate-50'}`}>
                  <item.icon className="h-4 w-4" />
                  <span className="hidden sm:block">{item.label}</span>
                </button>
              ))}
            </div>
            <div className="flex items-center gap-4">
              {userEmail && <span className="text-sm font-bold text-indigo-600">{userEmail}</span>}
              <button onClick={() => { localStorage.removeItem('auth_token'); navigate('landing'); }} className="text-sm font-bold text-slate-500 hover:text-slate-700 transition-colors flex items-center gap-1">
                <Lock className="h-4 w-4" /> Logout
              </button>
            </div>
          </div>
        </div>
      </div>
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">{children}</main>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────────
// PAGE 8: PREVIOUS EXPLANATIONS (HISTORY)
// ─────────────────────────────────────────────────────────────────
function HistoryPage({ navigate, setExplanationData, setPredictionData }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetch(`${API}/history`, {
      headers: { 'Authorization': `Bearer ${localStorage.getItem('auth_token')}` }
    })
      .then(r => { if (!r.ok) { if(r.status === 401) navigate('login'); else throw new Error('Failed to load history'); } return r.json(); })
      .then(data => setHistory(data.history || []))
      .catch(e => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  function handleOpen(item) {
    setPredictionData(item.prediction);
    setExplanationData(item.explanation);
    navigate('explanations');
  }

  return (
    <DashboardShell navigate={navigate} step={4}>
      <div className="max-w-4xl mx-auto">
        <h1 className="text-2xl font-extrabold text-slate-900 mb-2">Previous Explanations</h1>
        <p className="text-slate-600 mb-8">View your past credit risk assessments and AI explanations.</p>
        
        {loading ? <div className="p-12 text-center text-slate-500"><Loader2 className="h-8 w-8 animate-spin mx-auto mb-2" /> Loading records...</div> :
         error ? <div className="p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-700">{error}</div> :
         history.length === 0 ? <div className="p-12 text-center bg-white rounded-2xl border border-slate-200">No past records found.</div> :
         <div className="grid gap-4">
           {history.map(item => {
             const pred = item.prediction || {};
             const isHigh = pred.risk_band === 'HIGH';
             const dt = new Date(item.created_at).toLocaleString();
             const appName = item.explanation?.applicant_name;
             const heading = appName ? `${appName} - Report` : `Report run on ${dt}`;
             const subtext = appName ? dt : "";

             return (
               <div key={item.id} onClick={() => handleOpen(item)} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 hover:border-indigo-300 hover:shadow-md transition-all cursor-pointer flex items-center justify-between">
                 <div>
                   <p className="text-sm font-bold text-indigo-900 mb-1">{heading} <span className="text-xs font-normal text-slate-400 ml-2">{subtext}</span></p>
                   <div className="flex items-center gap-3 mb-2">
                     <span className={`px-2.5 py-1 rounded-md text-xs font-bold ${isHigh ? 'bg-rose-100 text-rose-700' : 'bg-emerald-100 text-emerald-700'}`}>{pred.risk_band} RISK</span>
                     <span className="font-bold text-slate-900">{Math.round((pred.probability || 0) * 100)}% Default Prob.</span>
                   </div>
                   {item.summary?.top_risk_factors?.length > 0 && <p className="text-sm text-slate-600 truncate max-w-lg">Top risk factor: {item.summary.top_risk_factors[0]?.feature || item.summary.top_risk_factors[0]}</p>}
                 </div>
                 <ChevronRight className="h-5 w-5 text-slate-400" />
               </div>
             );
           })}
         </div>}
      </div>
    </DashboardShell>
  );
}

// ─────────────────────────────────────────────────────────────────
// ROOT APP
// ─────────────────────────────────────────────────────────────────
export default function App() {
  const [page, setPage] = useState('landing');
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [extractionData, setExtractionData] = useState(null);
  const [predictionData, setPredictionData] = useState(null);
  const [explanationData, setExplanationData] = useState(null);

  function navigate(p) {
    if (['upload', 'features', 'prediction', 'explanations', 'history'].includes(p) && !isLoggedIn) { setPage('login'); return; }
    setPage(p);
    window.scrollTo(0, 0);
  }

  if (page === 'landing') return <LandingPage navigate={navigate} />;
  if (page === 'register') return <RegisterPage navigate={navigate} />;
  if (page === 'login') return <LoginPage navigate={navigate} onLogin={() => setIsLoggedIn(true)} />;
  if (page === 'upload') return <UploadPage navigate={navigate} setExtractionData={setExtractionData} />;
  if (page === 'features') return <FeaturesPage navigate={navigate} extractionData={extractionData} setPredictionData={setPredictionData} />;
  if (page === 'prediction') return <PredictionPage navigate={navigate} predictionData={predictionData} extractionData={extractionData} setExplanationData={setExplanationData} />;
  if (page === 'explanations') return <ExplanationsPage navigate={navigate} explanationData={explanationData} predictionData={predictionData} />;
  if (page === 'history') return <HistoryPage navigate={navigate} setExplanationData={setExplanationData} setPredictionData={setPredictionData} />;
  return <LandingPage navigate={navigate} />;
}
