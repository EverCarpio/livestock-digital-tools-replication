"""Figure 4. Co-authorship network of the ten most productive authors and their co-authors.

(a) ego network (four components; two rows), (b) community sizes in the main component,
(c) new authors and co-authorship edges per year.
"""
from auth import *
from style import *
from config import LOUVAIN_SEED
import numpy as np, re, matplotlib.patheffects as pe
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
E,cnt,per=build()
# full-name map (positional alignment of author and author_full_names)
full={}
for a,f in zip(M.author,M.author_full_names):
    A_=[x.strip() for x in str(a).split(';')]; F_=[x.strip() for x in str(f).split(';')]
    if len(A_)==len(F_):
        for x,y in zip(A_,F_):
            y=re.sub(r'\s*\(\d+\)\s*$','',y).strip()
            if ',' in y: last,first=[t.strip() for t in y.split(',',1)]; y=f'{first} {last}'
            if len(y)>len(full.get(nm(x),'')): full[nm(x)]=y
W=E.groupby(['s','t']).SR.nunique().reset_index(name='weight')
G=nx.from_pandas_edgelist(W,'s','t','weight')
cc=sorted(nx.connected_components(G),key=len,reverse=True)
assert (len(cnt),G.number_of_nodes(),len(cc),len(cc[0]))==(618,616,119,21)
cit=dict(zip(M.SR,pd.to_numeric(M.cited_by,errors='coerce').fillna(0)))
tc=Counter()
for sr,ps in per.items():
    for p in ps: tc[p]+=cit[sr]
top=sorted(cnt,key=lambda a:(-cnt[a],-tc[a],a))[:10]
nodes=set(top)
for t in top: nodes|=set(G.neighbors(t))
H=G.subgraph(nodes).copy()
assert (H.number_of_nodes(),H.number_of_edges(),nx.number_connected_components(H))==(40,178,4)
part=cl.best_partition(ordered(H),random_state=LOUVAIN_SEED)
sz=Counter(part.values()); order=[c for c,_ in sz.most_common()]
comm={n:order.index(c)+1 for n,c in part.items()}
print('ego communities',sorted(sz.values(),reverse=True))
assert sorted(sz.values(),reverse=True)==[14,10,7,5,4]
mainp=cl.best_partition(ordered(G.subgraph(cc[0])),random_state=LOUVAIN_SEED)
msz=sorted(Counter(mainp.values()).values(),reverse=True); assert msz==[14,7]
strength=dict(H.degree(weight='weight'))
print('strength range',min(strength.values()),max(strength.values()), 'weights',Counter(d['weight'] for *_,d in H.edges(data=True)))
missing=[n for n in H if n not in full]; print('no full name',missing)
def label(n):
    f=full.get(n,n).title() if full.get(n,n).isupper() else full.get(n,n)
    return f+(' *' if n in top else '')
def ns(s): return 40 if s<=3 else 90 if s<=7 else 160 if s<=11 else 250
COL={i:COMMUNITY[i-1] for i in range(1,6)}
fig=plt.figure(figsize=(FIG_WIDTH,8.0))
outer=fig.add_gridspec(2,1,height_ratios=[4.85,2.0],hspace=0.17,left=0.095,right=0.985,top=0.985,bottom=0.075)
gs=outer[0].subgridspec(3,1,height_ratios=[2.55,1.85,0.42],hspace=0.04)
comps=sorted(nx.connected_components(H),key=len,reverse=True)
def circ(nl,cx,cy,r,start=90):
    k=len(nl); return {n:(cx+r*np.cos(np.radians(start-360*i/k)),cy+r*np.sin(np.radians(start-360*i/k))) for i,n in enumerate(nl)}
def order_by_comm(nl): return sorted(nl,key=lambda n:(comm[n],-strength[n],n))
def draw(ax,S,pos,centers,VERT=()):
    nx.draw_networkx_edges(S,pos,ax=ax,width=[0.45+0.5*(S[u][v]['weight']-1) for u,v in S.edges()],edge_color=EDGE_GREY,alpha=0.55)
    nl=list(S)
    nx.draw_networkx_nodes(S,pos,ax=ax,nodelist=nl,node_size=[ns(strength[n]) for n in nl],node_color=[COL[comm[n]] for n in nl],edgecolors='black',linewidths=0.5)
    for n in nl:
        ctr=np.array(centers[n]); v=np.array(pos[n])-ctr; v=v/(np.linalg.norm(v)+1e-9)
        if n in VERT: v=np.array([0.0,np.sign(v[1])])
        r=np.sqrt(ns(strength[n]))/2+1.5
        ha='left' if v[0]>0.25 else 'right' if v[0]<-0.25 else 'center'
        va='bottom' if v[1]>0.25 else 'top' if v[1]<-0.25 else 'center'
        ax.annotate(label(n),pos[n],xytext=(v[0]*r,v[1]*r),textcoords='offset points',ha=ha,va=va,fontsize=FS_NODE_LABEL,
            fontweight='bold' if n in top else 'normal',zorder=5,path_effects=HALO)
# main component: one circle per community
ax=fig.add_subplot(gs[0]); ax.axis('off')
S=H.subgraph(comps[0]); cs=sorted({comm[n] for n in S})
pos={};cen={}
geo={cs[0]:(0,0,1.0,90),cs[1]:(2.55,0,0.62,180)}
for c in cs:
    nl=order_by_comm([n for n in S if comm[n]==c])
    if c==cs[1]:  # put nodes tied to the other community on the side facing it
        nl=sorted(nl,key=lambda n:-sum(1 for m in S.neighbors(n) if comm[m]!=c))
        k=len(nl); ang=[180+360*((i+1)//2)/k*(1 if i%2 else -1) for i in range(k)]
        x0,y0,r,_=geo[c]; p={n:(x0+r*np.cos(np.radians(a)),y0+r*np.sin(np.radians(a))) for n,a in zip(nl,ang)}
    else:
        x0,y0,r,st=geo[c]; p=circ(nl,x0,y0,r,st)
    pos.update(p); cen.update({n:geo[c][:2] for n in nl})
draw(ax,S,pos,cen); ax.set_xlim(-2.12,4.72); ax.set_ylim(-1.3,1.3); ax.set_aspect('equal')
panel(ax,'a',network=True)
ax=fig.add_subplot(gs[1]); ax.axis('off')
pos={};cen={};VERT=set()
thai,sa,it=comps[1],comps[2],comps[3]
hubs=[n for n in sorted(thai,key=lambda n:(-strength[n],n)) if n in top]; rim=sorted([n for n in thai if n not in top],key=lambda n:(-strength[n],n))
TX=4.5
pos.update(circ(rim,TX,2.5,2.0,90-180/len(rim))); cen.update({n:(TX,2.5) for n in rim})
pos.update({hubs[0]:(TX-0.45,2.5),hubs[1]:(TX+0.45,2.5)}); cen.update({hubs[0]:(TX+1,2.5),hubs[1]:(TX-1,2.5)})
def by(names,group): 
    m={label(n).split(' *')[0].split()[-1]:n for n in group}; return [m[x] for x in names]
nl=by(['Makombe','Dzama','Mapiye','Mapiye','Molotsi'],sa) if False else None
sa_l=sorted(sa,key=lambda n:label(n))
order=[]
for key in ['Makombe','Molotsi','Cletos','Obvious','Dzama']:
    order+= [n for n in sa_l if key in label(n) and n not in order][:1]
assert len(order)==5, [label(n) for n in sa_l]
pos.update(circ(order,11.2,2.4,1.15,90)); cen.update({n:(11.2,2.4) for n in order})
it_l=sorted(it,key=lambda n:-len(label(n)))
order=[it_l[0],it_l[3],it_l[1],it_l[2]]
pos.update(circ(order,16.9,2.5,1.0,90)); cen.update({n:(16.9,2.5) for n in order})
S=H.subgraph(set(thai)|set(sa)|set(it))
draw(ax,S,pos,cen,VERT); ax.set_xlim(0,20); ax.set_ylim(0.2,4.8); ax.set_aspect('equal')
lg=fig.add_subplot(gs[2,:]); lg.axis('off')
h1=[Patch(facecolor=COL[i],edgecolor='black',lw=0.4,label=str(i)) for i in range(1,6)]
h2=[Line2D([],[],marker='o',ls='',mfc='#bbbbbb',mec='black',mew=0.5,ms=np.sqrt(ns(s)),label=l) for s,l in [(1,'1–3'),(5,'4–7'),(9,'8–11'),(12,'≥ 12')]]
ws=sorted({d['weight'] for *_,d in H.edges(data=True)})
h3=[Line2D([],[],color=EDGE_GREY,lw=0.5+0.45*(w-1),label=str(w)) for w in ws]
for hs,t,x,cs in [(h1,'Community',0.0,0.8),(h2,'Node strength',0.37,1.2),(h3,'Shared articles',0.80,0.7)]:
    l=lg.legend(handles=hs,title=t,ncol=len(hs),loc='center left',bbox_to_anchor=(x,0.5),handletextpad=0.45 if t=='Community' else 0.75,columnspacing=cs,borderaxespad=0)
    l._legend_box.align='left'; l._legend_box.sep=9; lg.add_artist(l)
bot=outer[1].subgridspec(1,2,wspace=0.34)
axb=fig.add_subplot(bot[0,0])
size_panel(axb,msz,'Number of authors',title='Communities by size (main component)')
axb.set_xlim(-0.3,len(msz)-0.7); axb.set_ylim(5,16); panel(axb,'b')
yrs=list(range(2017,2027))
ec=E.groupby('year').size(); ep=ec/ec.max()
co=pd.concat([E[['s','year']].rename(columns={'s':'A'}),E[['t','year']].rename(columns={'t':'A'})]).drop_duplicates()
nc=co.groupby('A').year.min().value_counts(); npct=nc/nc.max()
axc=fig.add_subplot(bot[0,1])
series_panel(axc,yrs,[npct.get(y,0) for y in yrs],[ep.get(y,0) for y in yrs],'New authors (nodes)','Co-authorship (edges)')
panel(axc,'c')
print('nodes%',{y:round(float(npct.get(y,0)),2) for y in yrs}); print('edges%',{y:round(float(ep.get(y,0)),2) for y in yrs})
save(fig,4)
