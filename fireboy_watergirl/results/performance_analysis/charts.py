"""Figures in Vietnamese. Values use simulated seconds, rates are displayed in %."""
from analysis import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                    'axes.spines.left':False,'axes.edgecolor':'#cdd9df','axes.labelcolor':'#375365',
                    'xtick.color':'#375365','ytick.color':'#375365','text.color':'#173448','axes.titleweight':'bold',
                    'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True})
ink='#173448';blue='#2562A5';teal='#007967';orange='#bf512f';gold='#dc9827';grey='#e4ebee'
colors=[blue,teal];levels=np.arange(1,9);L=[f'L{i}' for i in levels]
def head(fig,title,subtitle):
    fig.text(.045,.952,title,fontsize=16,weight='bold',va='top')
    fig.text(.045,.887,subtitle,fontsize=10.5,va='top',color='#456174')
def finish(fig,name):
    Path('figures').mkdir(exist_ok=True)
    fig.savefig('figures/'+name+'.png',dpi=165,bbox_inches='tight',pad_inches=.22,facecolor='white')
    plt.close(fig)
def legend(ax):
    ax.legend(handles=[Patch(color=c,label=labels[p]) for p,c in zip(main,colors)],frameon=False,ncol=2,loc='upper right')
def performance(d,o,s):
    v=o.query("scope=='level'").set_index(['pair','level'])
    fig,ax=plt.subplots(figsize=(11,5.8));fig.subplots_adjust(top=.79,bottom=.13,left=.085,right=.97)
    head(fig,'Tỷ lệ hoàn thành khi ghép cùng HProxy','Mỗi cột gồm 600 lượt, chia đều cho hai vai và ba seed huấn luyện.')
    for j,p in enumerate(main):
        vals=100*v.loc[p].success_rate
        b=ax.bar(levels+(j-.5)*.39,vals,width=.36,color=colors[j])
        ax.bar_label(b,labels=[f'{x:.2f}'.rstrip('0').rstrip('.') for x in vals],padding=4,fontsize=9,color=colors[j],weight='bold')
    ax.set(xticks=levels,xticklabels=L,ylim=(0,111),ylabel='Hoàn thành (%)');ax.grid(axis='y',color=grey);legend(ax)
    finish(fig,'success_rate_by_level')
    fig,axs=plt.subplots(2,4,figsize=(12,6.8),sharey=True)
    fig.subplots_adjust(top=.775,hspace=.58,wspace=.2,bottom=.115,left=.075,right=.97)
    head(fig,'Phân bố thời gian của các lượt thành công','Hộp từ Q1 đến Q3, vạch giữa là trung vị. Râu tới 1,5 × IQR, chấm là giá trị ngoài râu. n là số lượt thắng.')
    for i,ax in enumerate(axs.flat,1):
        ax.set_title('L'+str(i),loc='left',fontsize=11,pad=3)
        labs=[]
        for j,p in enumerate(main):
            a=d.loc[(d.pair==p)&(d.level==i),'completion_s'].dropna()
            labs.append(('SP' if j==0 else 'PPO-BC')+f' · n={len(a)}')
            if len(a):
                ax.boxplot(a,positions=[j],widths=.48,patch_artist=True,boxprops=dict(facecolor=colors[j],alpha=.74,edgecolor=colors[j]),
                    medianprops=dict(color=ink,lw=2),flierprops=dict(marker='o',markersize=2.7,markeredgewidth=0,markerfacecolor=colors[j],alpha=.58))
            else:ax.text(j,27,'—',ha='center',fontsize=16,color='#85969d')
        ax.set(xticks=[0,1],xticklabels=labs,xlim=(-.6,1.6),ylim=(-1,61));ax.tick_params(axis='x',labelsize=8.5)
        ax.grid(axis='y',color=grey)
    fig.text(.012,.47,'Giây mô phỏng',rotation=90,va='center')
    finish(fig,'completion_time_distribution')
    fig,axs=plt.subplots(1,2,figsize=(11,6.4),sharey=True)
    fig.subplots_adjust(top=.735,wspace=.15,left=.09,right=.96,bottom=.12)
    head(fig,'Nguyên nhân kết thúc từng lượt','Tỷ lệ trên toàn bộ lượt. Mỗi đội được tính một lần, kể cả khi cả hai cùng chết.')
    for j,p in enumerate(main):
        ax=axs[j];left=np.zeros(8);ax.set_title(labels[p],fontsize=12,loc='left')
        for k,c in [('death_rate',orange),('timeout_rate','#637c98'),('success_rate',teal)]:
            y=100*v.loc[p,k].to_numpy()
            ax.barh(levels,y,left=left,height=.68,color=c)
            for i,val in enumerate(y):
                if val>10:ax.text(left[i]+val/2,i+1,f'{val:.1f}',ha='center',va='center',color='white',fontsize=9,weight='bold')
            left+=y
        ax.set(yticks=levels,yticklabels=L,xlim=(0,100),ylim=(8.55,.45),xlabel='Tỷ lệ (%)')
    fig.legend(handles=[Patch(color=c,label=l) for c,l in [(orange,'Chết'),('#637c98','Hết giờ'),(teal,'Thành công')]],ncol=3,loc='upper right',bbox_to_anchor=(.97,.855),frameon=False)
    finish(fig,'episode_outcomes')
    fig,axs=plt.subplots(1,2,figsize=(11.4,6),sharey=True)
    fig.subplots_adjust(top=.755,wspace=.12,bottom=.13,left=.08,right=.97)
    head(fig,'Độ nhạy với seed huấn luyện','Mỗi ký hiệu là 200 lượt sau khi gộp hai vai. Đường ngang nối giá trị thấp nhất và cao nhất.')
    for j,p in enumerate(main):
        ax=axs[j];u=s[(s.pair==p)&(s.metric=='success_rate')&(s.level!='macro_seed')]
        arr=100*u[['seed_0','seed_1','seed_2']].values
        ax.hlines(levels,arr.min(axis=1),arr.max(axis=1),color='#9bb4c5',lw=2)
        for k,m in enumerate('os^'):
            ax.scatter(arr[:,k],levels+(k-1)*.15,c=[blue,orange,teal][k],marker=m,s=38,label=f'Seed {k}')
        ax.set_title(labels[p],loc='left',fontsize=12);ax.set(xlim=(-3,103),yticks=levels,yticklabels=L,ylim=(8.6,.4),xlabel='Tỷ lệ hoàn thành (%)')
        ax.grid(axis='x',color=grey)
    axs[1].legend(ncol=3,loc='upper right',frameon=False,bbox_to_anchor=(1,1.15))
    finish(fig,'success_rate_by_seed')
    fig,axs=plt.subplots(1,3,figsize=(11.7,5.2))
    fig.subplots_adjust(top=.745,left=.08,right=.98,wspace=.26,bottom=.15)
    head(fig,'Xác suất cả đội hoàn thành trước một mốc thời gian','Mẫu số giữ nguyên 600 lượt mỗi phương pháp mỗi level. Lượt thất bại không đóng góp vào đường tích lũy.')
    for ax,i in zip(axs,[3,5,8]):
        for j,p in enumerate(main):
            g=d[(d.pair==p)&(d.level==i)]
            a=np.sort(g.completion_s.dropna())
            ax.step(np.r_[0,a,60],np.r_[0,np.arange(1,len(a)+1),len(a)]/len(g)*100,where='post',color=colors[j],lw=2.4,label=labels[p])
        ax.set_title('L'+str(i),loc='left');ax.grid(color=grey)
        ax.set(ylim=(-.03,1.15) if i==8 else (-2,105),xlim=(0,60),xlabel='Giây mô phỏng')
    axs[0].set_ylabel('Đã hoàn thành (%)');axs[2].set_title('L8 · thang 0–1%',loc='left')
    axs[1].legend(frameon=False,fontsize=9,loc='upper left')
    finish(fig,'success_by_deadline')

def coordination(d,o,logs):
    level=o.query("scope=='level'").set_index(['pair','level'])
    fig,axs=plt.subplots(1,3,figsize=(12,5.3))
    fig.subplots_adjust(top=.705,left=.08,right=.975,wspace=.21,bottom=.135)
    head(fig,'Tín hiệu phối hợp theo cơ chế','Cờ nghi lỗi chỉ xét timeout trên L3–8. Dấu gạch ngang chỉ level không có bộ phát hiện hỗ trợ.')
    for ax,(k,lab) in zip(axs,[('coordination_failure_proxy_rate','Lượt có cờ nghi lỗi'),('mechanism_coverage','Độ phủ cơ chế'),('support_rate','Lượt có hỗ trợ')]):
        for j,p in enumerate(main):
            vals=100*level.loc[p,k].values[2:]
            ax.barh(levels[2:]+(j-.5)*.34,vals,height=.31,color=colors[j])
        if k=='support_rate':
            for i in [3,4,8]:ax.text(4,i,'—',va='center',color='#667e8b')
        ax.set(yticks=levels[2:],yticklabels=L[2:],ylim=(8.5,2.5),xlim=(0,101),xlabel='Tỷ lệ (%)')
        ax.grid(axis='x',color=grey);ax.set_title(lab,fontsize=11,loc='left')
    fig.legend(handles=[Patch(color=c,label=labels[p]) for p,c in zip(main,colors)],loc='upper right',bbox_to_anchor=(.985,.83),frameon=False,ncol=2)
    finish(fig,'coordination_metrics')
    fig,axs=plt.subplots(2,1,figsize=(11.5,7.1),sharex=True)
    fig.subplots_adjust(top=.785,bottom=.12,hspace=.37,left=.105,right=.965)
    head(fig,'L5   |   Hai lượt cùng seed, khác thời điểm tới đích','PPO điều khiển Fireboy, seed train 1, seed đánh giá 810021. Trục ngang chỉ hiển thị 360 tick đầu.')
    for ax,p,title in zip(axs,main,['SP + HProxy   ·   Hết giờ ở tick 3.600','PPO-BC + HProxy   ·   Thắng ở tick 293']):
        ts=next(v for k,v in logs.items() if k.startswith('L05_'+p))[:360]
        ax.axhspan(600,630,color='#bac8d0',alpha=.7)
        for j,c in enumerate([orange,blue]):
            y=np.array([t['xy'][j][0] for t in ts]);x=np.arange(1,len(ts)+1)
            ax.plot(x,y,color=c,lw=2)
            ok=np.array([t['goals'][j] for t in ts])
            ax.plot(x,np.where(ok,y,np.nan),color=c,lw=6,solid_capstyle='round')
        for t0 in ts:
            if any(a[0]=='cooperation' for a in t0['events']):
                x0=t0['tick'];ax.axvline(x0,color=teal,lw=1.3);ax.text(x0+3,75,str(x0),color=teal,fontsize=9)
        ax.grid(axis='y',color=grey);ax.set_title(title,fontsize=11,loc='left');ax.set(xlim=(0,360),ylim=(0,1220),ylabel='Tọa độ x (px)')
    axs[1].set_xlabel('Tick vật lý  ·  60 tick = 1 giây')
    fig.legend(handles=[Line2D([0],[0],color=orange,lw=2,label='Fireboy'),Line2D([0],[0],color=blue,lw=2,label='Watergirl'),Patch(color='#bac8d0',label='Cửa'),Line2D([0],[0],color=teal,label='Hỗ trợ được ghi nhận'),Line2D([0],[0],color=ink,lw=5,label='Đang ở đích')],loc='upper right',bbox_to_anchor=(.97,.858),ncol=5,frameon=False,fontsize=9)
    finish(fig,'relay_trajectory_L5')
    fig,ax=plt.subplots(figsize=(11,5.8));fig.subplots_adjust(top=.78,left=.2,bottom=.15,right=.96)
    head(fig,'Tỷ lệ hoàn thành của năm tổ hợp','Cùng một HProxy cho từng level. Hai hàng đầu là so sánh chính, ba hàng sau là đối chứng.')
    mat=np.array([level.loc[p,'success_rate'].values for p in pairs])*100
    ax.imshow(mat,aspect='auto',cmap=LinearSegmentedColormap.from_list('pct',['#f1f6f8','#97c7c2','#00645e']),vmin=0,vmax=100)
    for (y,x),n in np.ndenumerate(mat):ax.text(x,y,f'{n:.1f}%',ha='center',va='center',color='white' if n>=72 else ink,weight='bold' if y<2 else 'normal')
    ax.set(xticks=np.arange(8),xticklabels=L,yticks=np.arange(5),yticklabels=names)
    ax.axhline(1.5,color='white',lw=5);ax.tick_params(pad=9)
    finish(fig,'success_rate_by_partner')
