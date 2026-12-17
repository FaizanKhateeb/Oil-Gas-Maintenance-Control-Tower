"""Oil & Gas Maintenance Control Tower — fictional portfolio demonstration."""
import pandas as pd
import streamlit as st
from tower.data import AS_OF, START, END, PRIORITIES, STATUSES, load_data
from tower.analytics import (filter_orders, enrich, pm_metrics, reliability, kpis, pm_trend,
                             backlog_trend, reliability_trend, excel_bytes)
from tower.insights import insights, planning_queue
from tower import charts
from tower.ui import CSS, header, metrics, fmt, chart, table

st.set_page_config(page_title='Maintenance Control Tower', page_icon='⚙️', layout='wide')
st.markdown(CSS, unsafe_allow_html=True)
@st.cache_data
def dataset(): return load_data()
wo, assets, events = dataset()
PAGES=['Control tower','Work orders','Preventive maintenance','Backlog','Reliability','Planning & scheduling','AI insights']
COLS=['work_order','equipment_id','equipment_description','maintenance_type','priority','status','planned_start','planned_finish','actual_finish','estimated_mh','technician','activity','progress','remaining_mh','readiness','constraint','area']
with st.sidebar:
    st.markdown('### ◈ MAINT / CT')
    st.caption('FICTIONAL REFINERY · PORTFOLIO DEMO')
    page=st.radio('Workspace',PAGES,label_visibility='collapsed',key='page')
    st.divider()
    st.markdown('**GLOBAL FILTERS**')
    def reset():
        for key in ['dates','equipment','priority','status','areas','types','search']: st.session_state.pop(key,None)
    st.button('Reset filters',on_click=reset,use_container_width=True)
    dates=st.date_input('Planned finish / observation dates',value=(START.date(),END.date()),min_value=START.date(),max_value=END.date(),key='dates')
    equipment=st.multiselect('Equipment',sorted(assets.equipment_id),key='equipment')
    areas=st.multiselect('Process area',sorted(assets.area.unique()),key='areas')
    priority=st.multiselect('Priority',PRIORITIES,key='priority')
    status=st.multiselect('Status',STATUSES,key='status')
    types=st.multiselect('Maintenance type',sorted(wo.maintenance_type.unique()),key='types')
    search=st.text_input('Search work orders',placeholder='WO, asset, activity, technician',key='search')
    st.caption('Synthetic snapshot · 17 Dec 2026\n\nNot connected to a CMMS or live plant.')
if not isinstance(dates,(list,tuple)) or len(dates)!=2:
    st.info('Select a start and end date to continue.'); st.stop()
lo,hi=map(pd.Timestamp,dates)
d=enrich(filter_orders(wo,lo,hi,equipment,priority,status,areas,types,search))
cohort=assets.loc[assets.equipment_id.isin(equipment) if equipment else assets.equipment_id.notna()]
if areas: cohort=cohort[cohort.area.isin(areas)]
if priority or status or types or search.strip(): cohort=cohort[cohort.equipment_id.isin(d.equipment_id)]
ids=cohort.equipment_id.tolist()
r,per,history=reliability(events,ids,lo,hi)
k=kpis(d,r); p=pm_metrics(d); q=planning_queue(d)
open_orders=d[d.status!='Completed']; trend=pm_trend(d)
header('OIL & GAS MAINTENANCE CONTROL TOWER',f'{page.upper()}  /  Synthetic snapshot 17 Dec 2026  ·  {len(d):,} work orders  ·  {len(ids)} assets in reliability scope')
st.caption('Work-order filters use planned finish dates. Reliability uses the selected asset cohort and the historical portion of the date window; status/priority/type/search narrow the cohort, not individual breakdown events.')

def group(frame,key,value=None):
    if value: return frame.groupby(key,as_index=False,observed=True)[value].sum()
    return frame.groupby(key,observed=True).size().rename('orders').reset_index()
def pair(a,b):
    c1,c2=st.columns(2)
    with c1: chart(*a)
    with c2: chart(*b)
def export_panel():
    with st.expander('Export filtered reports',expanded=page=='Work orders'):
        c1,c2=st.columns(2)
        c1.download_button('Download work orders · CSV',d.to_csv(index=False).encode('utf-8-sig'),'maintenance_work_orders.csv','text/csv',use_container_width=True)
        c2.download_button('Download analytics · Excel',excel_bytes({'Work orders':d,'KPI summary':pd.DataFrame([k]),'PM monthly':trend,'Asset reliability':per,'Breakdown history':history,'Planning queue':q}),'maintenance_control_tower.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',use_container_width=True)
if page=='Control tower':
    metrics([('Total work orders',fmt(k['total']),'Filtered population'),('Open work orders',fmt(k['open']),'All non-completed orders','#548bfa'),('Completed work orders',fmt(k['completed']),'Closed at snapshot','#47d7a0'),('Overdue work orders',fmt(k['overdue']),'Open · finish before snapshot','#ffac62'),('PM compliance',fmt(k['pm'],'%',1),'On-time / due PM','#47d7a0'),('Maintenance backlog',fmt(k['backlog'],' mh',1),'Estimated remaining effort','#ffac62'),('Equipment availability',fmt(k['availability'],'%',2),'Breakdown-only estimate','#47d7a0'),('MTTR',fmt(k['mttr'],' h',1),'Mean completed repair duration'),('MTBF',fmt(k['mtbf'],' h',1),'Pooled uptime / failures')])
    pair(('Work-order status',charts.donut(group(d,'status'),'status','orders'),'ovstatus'),('Backlog by priority',charts.bar(group(open_orders,'priority','remaining_mh'),'priority','remaining_mh'),'ovbacklog'))
    pair(('Monthly PM compliance',charts.line(trend,'month','compliance',percent=True),'ovpm'),('Top downtime assets',charts.bar(per.nlargest(10,'downtime').sort_values('downtime'),'downtime','equipment_id',True),'ovdown'))
    st.subheader('Priority planning queue'); table(q.head(12),['work_order','equipment_id','activity','priority','status','planned_finish','remaining_mh','readiness'])
elif page=='Work orders':
    c1,c2=st.columns(2); field=c1.selectbox('Sort by',COLS,index=7); descending=c2.checkbox('Descending')
    table(d.sort_values(field,ascending=not descending,na_position='last'),COLS)
    st.caption('Read-only simulated register. Click column headers to sort; use global search and filters to narrow the register.')
elif page=='Preventive maintenance':
    metrics([('Planned PM',fmt(p['planned']),'All PM in date scope'),('Completed PM',fmt(p['completed']),'Includes late completion','#47d7a0'),('Overdue PM',fmt(p['overdue']),'Open · past due','#ffac62'),('PM compliance',fmt(p['compliance'],'%',1),'On-time / due PM','#47d7a0'),('Due PM',fmt(p['due']),'Due on or before snapshot'),('On-time PM',fmt(p['ontime']),'Completed by planned finish')])
    pair(('Monthly compliance',charts.line(trend,'month','compliance',percent=True),'pmline'),('Monthly due and on-time PM',charts.bar(trend.melt(id_vars='month',value_vars=['due','on_time'],var_name='measure',value_name='orders'),'month','orders',color='measure').update_layout(barmode='group'),'pmcounts'))
    st.subheader('Upcoming PM · next 30 days'); upcoming=d[(d.maintenance_type=='Preventive')&(d.status!='Completed')&d.planned_finish.between(AS_OF,AS_OF+pd.Timedelta(days=30))]; table(upcoming.sort_values('planned_finish'),COLS)
elif page=='Backlog':
    metrics([('Backlog hours',fmt(k['backlog'],' mh',1),'Includes future open work'),('Ready work',fmt(open_orders.readiness.eq('Ready').sum()),'Orders ready / in progress','#47d7a0'),('Not-ready work',fmt(open_orders.readiness.eq('Not ready').sum()),'Constraints unresolved','#ffac62')])
    aging=open_orders.assign(age_band=pd.cut(open_orders.age_days,[-1,30,60,90,float('inf')],labels=['0–30 d','31–60 d','61–90 d','90+ d']))
    pair(('Backlog by priority',charts.bar(group(open_orders,'priority','remaining_mh'),'priority','remaining_mh'),'bp'),('Top 10 assets by remaining hours',charts.bar(group(open_orders,'equipment_id','remaining_mh').nlargest(10,'remaining_mh').sort_values('remaining_mh'),'remaining_mh','equipment_id',True),'be'))
    pair(('Backlog ageing · remaining hours',charts.bar(group(aging,'age_band','remaining_mh'),'age_band','remaining_mh'),'ba'),('Readiness · work orders',charts.donut(group(open_orders,'readiness'),'readiness','orders'),'br'))
    chart('Weekly reconstructed open workload (original estimated hours)',charts.line(backlog_trend(d,lo,hi),'week','hours'),'bt'); st.caption('Historical curve uses original estimates for jobs open at each week-end; not historical remaining hours or actual labor records.')
    table(q,['work_order','equipment_id','priority','status','age_days','remaining_mh','readiness','constraint'])
elif page=='Reliability':
    metrics([('Availability',fmt(r['availability'],'%',2),'Breakdown-only / 24 h exposure','#47d7a0'),('MTTR',fmt(r['mttr'],' h',1),'Repairs started & restored in window'),('MTBF',fmt(r['mtbf'],' h',1),'Pooled uptime per failure'),('Failure starts',fmt(r['failures']),'Within selected observation'),('Downtime',fmt(r['downtime'],' h',1),'Clipped to observation','#ffac62'),('Asset exposure',fmt(r['exposure'],' h',0),'24 h × observed assets')])
    rt=reliability_trend(events,ids,lo,hi)
    pair(('Top 10 downtime assets',charts.bar(per.nlargest(10,'downtime').sort_values('downtime'),'downtime','equipment_id',True),'rel1'),('Monthly availability',charts.line(rt,'month','availability',percent=True),'rel2'))
    pair(('Monthly MTBF',charts.line(rt,'month','mtbf'),'rel3'),('Monthly MTTR',charts.line(rt,'month','mttr'),'rel4'))
    st.subheader('Equipment breakdown history'); table(history.sort_values('failure_start',ascending=False)); st.subheader('Asset reliability register'); table(per)
elif page=='Planning & scheduling':
    c1,c2,c3=st.columns(3); mode=c1.radio('View',['Weekly','Monthly'],horizontal=True); anchor=pd.Timestamp(c2.date_input('Schedule anchor',AS_OF.date(),min_value=START.date(),max_value=END.date())); only=c3.checkbox('Critical priority only')
    if mode=='Weekly': s=anchor-pd.Timedelta(days=anchor.weekday()); e=s+pd.Timedelta(days=6)
    else: s=anchor.replace(day=1); e=s+pd.offsets.MonthEnd(0)
    scoped=d[d.priority=='P1 Critical'] if only else d
    fig, scheduled=charts.gantt(scoped,s,e)
    st.caption(f'{s:%d %b %Y} – {e:%d %b %Y} · {len(scheduled)} activities · White overlay = reported progress fraction; orange diamond = P1 priority, not CPM critical path.')
    chart('Maintenance schedule',fig,'gantt'); table(scheduled,COLS)
elif page=='AI insights':
    st.warning('AI-generated analytical recommendations · fictional data · not verified operational decisions. No work authorization, safety assessment or failure prediction.')
    findings,scores=insights(d,per)
    for title,severity,observation,recommendation in findings:
        with st.container(border=True):
            st.markdown(f'**{title}** · {severity}'); st.write(observation); st.markdown('**Recommendation:** '+recommendation)
    st.subheader('Asset anomaly screening'); st.caption('Isolation Forest on downtime, failure count and remaining backlog. Scores are relative, not failure probabilities. Requires at least 12 assets and variable inputs.')
    table(scores); st.subheader('Suggested planning queue'); table(q.head(25),['work_order','equipment_id','activity','priority','status','planned_finish','remaining_mh','readiness'])
if d.empty: st.info('No work orders match these filters. Adjust or reset filters.')
export_panel()
st.caption('DEMO ONLY  ·  Fictional asset IDs and maintenance history  ·  No operational authorization  ·  v1.0')
