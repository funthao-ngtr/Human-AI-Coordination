from replay_tools import *
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
ink='#16344b';blue='#2764a3';teal='#007767';fire='#c74c22';water='#206db6'
def save_fig(f,path):
    f.savefig(path,dpi=145,bbox_inches='tight',pad_inches=.2,facecolor='white')
    plt.close(f)
def setup():
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':ink,'axes.titlecolor':ink,
        'axes.spines.top':False,'axes.spines.left':False,'axes.spines.right':False,'axes.spines.bottom':False,
        'xtick.color':ink,'ytick.color':ink,'font.size':11,'axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0})
def plots(x):
    setup()
    tags=[k for k in labels if k!='team_direction']
    tab=pd.crosstab(x.tag,x.pair).loc[tags,pairs]
    f,ax=plt.subplots(figsize=(10.8,5.8))
    y=np.arange(len(tab))
    for j,p in enumerate(pairs):
        v=tab[p].to_numpy()
        bar=ax.barh(y+(j-.5)*.34,v,.31,color=[blue,teal][j],label=names[p])
        ax.bar_label(bar,padding=5,fontsize=10)
    ax.set(yticks=y,yticklabels=[labels[k] for k in tags],xlim=(0,2020),ylim=(len(y)-.5,-.5),xlabel='Số lượt trên 4.800 episode mỗi phương pháp')
    ax.grid(axis='x',color='#e0e7ea')
    ax.set_title('Thất bại khi ghép cùng HProxy',loc='left',weight='bold',pad=35,fontsize=17)
    ax.legend(loc='lower left',bbox_to_anchor=(0,1),ncol=2,frameon=False)
    save_fig(f,'figures/failure_frequency.png')
    ix=pd.MultiIndex.from_product([range(1,9),pairs])
    cols=['success']+tags
    rates=pd.crosstab([x.level,x.pair],x.tag).loc[ix,cols].to_numpy()/6
    f,ax=plt.subplots(figsize=(11,7.2))
    ax.imshow(rates,aspect='auto',cmap=LinearSegmentedColormap.from_list('progress',['#f3f7f9','#acdacf','#007867','#12435b']),vmin=0,vmax=100)
    heads=['Thắng','Chết','Lệch\nđích','Lệch\ncần','Thiếu vai\ntại cần','Thiếu\nnút sau','Một vai\ntới đích','Chưa\nbật','Chững','Khác']
    ax.set(yticks=range(16),yticklabels=[f'L{l}   {names[p]}' for l,p in ix],xticks=range(len(cols)),xticklabels=heads)
    ax.xaxis.tick_top()
    for i,row in enumerate(rates):
        for j,v in enumerate(row):
            ax.text(j,i,f'{v:.1f}' if v else '·',ha='center',va='center',color='white' if v>=53 else ink,fontsize=10)
    for i in range(2,16,2):ax.axhline(i-.5,color='white',lw=3)
    ax.axvline(.5,color='white',lw=4)
    ax.set_title('Kết quả theo level   /   % trong 600 lượt mỗi hàng',loc='left',weight='bold',pad=20,fontsize=16)
    f.text(.125,.06,'Dấu · là 0 lượt. Mỗi lượt chỉ được tính một lần. Tổng có thể lệch 0,1 do làm tròn.',fontsize=10)
    save_fig(f,'figures/patterns_by_level.png')
    f,axes=plt.subplots(1,2,figsize=(11.6,3.9))
    for ax,l,fields,xtitle in [(axes[0],7,['top','lift_rider_top','support','success'],['Thang lên','Chạm ở đỉnh','Hỗ trợ','Thắng']),
                              (axes[1],8,['both_visit','joint','team_on','success'],['Cả hai tới','Cùng lúc','Bật cần','Thắng'])]:
        for i,p in enumerate(pairs):
            a=x[x.level.eq(l)&x.pair.eq(p)].copy()
            a['top']=a.lift_top_ticks.gt(0)
            v=[int(a[k].sum()) for k in fields]
            b=ax.bar(np.arange(4)+(i-.5)*.4,v,.37,color=[blue,teal][i],label=names[p])
            ax.bar_label(b,padding=3,fontsize=10)
        ax.set(ylim=(0,680),xticks=range(4),xticklabels=xtitle,yticks=[0,200,400,600])
        ax.tick_params(axis='x',labelsize=10)
        ax.grid(axis='y',color='#e3eaed')
        ax.set_title(f'L{l}   /   '+('Thang nâng' if l==7 else 'Cần gạt chung'),loc='left',weight='bold',pad=12)
    f.legend(*axes[0].get_legend_handles_labels(),loc='upper right',frameon=False,ncol=2,bbox_to_anchor=(.91,1.12))
    f.text(.1,1.055,'Số lượt đạt từng mốc trên 600 lượt',fontsize=15,weight='bold')
    save_fig(f,'figures/mechanism_stages.png')
def panels(roster):
    setup()
    for level,group in roster.groupby('level'):
        n=len(group)
        f,axes=plt.subplots(n,2,figsize=(12,1.95*n+1),squeeze=False,gridspec_kw={'width_ratios':[1.4,1]})
        f.subplots_adjust(hspace=.76,wspace=.18,top=1-.94/(1.95*n+1),bottom=.55/(1.95*n+1))
        f.text(.08,.997,f'L{level}   /   Chuyển động và thời điểm chạm đích',weight='bold',fontsize=16,va='top')
        f.legend(handles=[Patch(color=fire,label='Fireboy'),Patch(color=water,label='Watergirl')],frameon=False,loc='upper right',ncol=2,bbox_to_anchor=(.94,1.01))
        f.text(.08,1-.45/(1.95*n+1),'Trái   Vị trí '+('dọc y (px), phía trên ứng với tầng cao' if level in [2,6,7] else 'ngang x (px)')+' theo tick     •     Phải   Các tick ở trong cửa riêng, chấm đen là lần đầu',fontsize=10,va='top')
        for (ax,bx),r in zip(axes,group.itertuples()):
            ts=ticks(r.case_id);xy=np.array([t['xy'] for t in ts]);g=np.array([t['goals'] for t in ts])
            axis=int(level in [2,6,7])
            for j,col in enumerate([fire,water]):
                ax.plot(np.arange(1,len(ts)+1),xy[:,j,axis],lw=1,color=col,alpha=.86)
                when=np.flatnonzero(g[:,j])+1
                if len(when):
                    bx.scatter(when,[1-j]*len(when),s=15,color=col,marker='|')
                    bx.scatter(when[0],1-j,s=18,color=ink)
                else:bx.text(len(ts)*.04,1-j,'Chưa tới',va='center',fontsize=9,color=col)
            if axis:ax.invert_yaxis()
            if level==8:ax.axhspan(895,985,color='#dec361',alpha=.25)
            for a in [ax,bx]:
                a.set_xlim(0,len(ts));a.grid(axis='x',color='#dce6ed');a.tick_params(labelsize=9)
            bx.set(yticks=[0,1],yticklabels=['W','F'],ylim=(-.52,1.52))
            ax.set_title(r.case_id,fontsize=10.5,loc='left',weight='bold')
            bx.set_title(labels.get(r.tag,'Thắng')+f'   ·   {r.ticks} tick',fontsize=10,loc='left')
        save_fig(f,R/f'level_{level:02}_trajectories.png')
if __name__=='__main__':
    d,x=load();roster=check(d,x);stages(d,x);plots(x);panels(roster)
