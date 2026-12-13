import React from 'react';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';
export default function StatCard({ label, value, change, note, icon: Icon, tone, down }) { return <div className="stat-card"><div className="stat-top"><span>{label}</span><div className={`stat-icon ${tone}`}><Icon size={19}/></div></div><div className="stat-value">{value}</div><div className="stat-foot"><span className={`stat-change ${down?'down':''}`}>{down?<ArrowDownRight size={14}/>:<ArrowUpRight size={14}/>} {change}</span><span>{note}</span></div></div>; }
