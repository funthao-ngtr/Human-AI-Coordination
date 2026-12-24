"""Figures in native units. No cross-game axis for performance."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from transfer_analysis import layouts,titles

INK='#17344b'
GREEN='#007765'
BLUE='#2870b2'
ORANGE='#c45620'
PURPLE='#8250a2'
def style():
    Path('figures').mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,'axes.labelcolor':INK,
        'axes.titleweight':'bold','axes.titlecolor':INK,'axes.spines.top':False,'axes.spines.right':False,
        'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':INK,'ytick.color':INK,
        'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True,'axes.titlepad':13})
def save(fig,name):
    fig.savefig('figures/'+name+'.png',dpi=165,bbox_inches='tight',pad_inches=.24,facecolor='white')
    plt.close(fig)
def seeds(op,fp):
    style()
    fig,axes=plt.subplots(1,2,figsize=(13,5.7))
    fig.subplots_adjust(wspace=.26,left=.18,top=.73,bottom=.14,right=.97)
    fig.text(.02,.965,'Lợi thế của PPO-BC khi ghép với cùng HProxy',weight='bold',fontsize=18,va='top')
    for ax,frame,idx,labs,title,unit,lim in [
      (axes[0],op.delta.unstack(),layouts,titles,'Overcooked','Chênh lệch điểm đội trong 400 bước',(-26,116)),
      (axes[1],fp.delta_pp.unstack(),range(1,9),['L'+str(i) for i in range(1,9)],'Fireboy & Watergirl','Chênh lệch tỷ lệ thắng (điểm phần trăm)',(-15,108))]:
        w=frame.loc[idx]
        y=np.arange(len(w))
        ax.axvline(0,color='#758895',lw=1.3)
        ax.set_xlim(*lim)
        for k in y[::2]:ax.axhspan(k-.46,k+.46,color='#f0f5f7',zorder=-1)
        for j,co in enumerate([BLUE,ORANGE,PURPLE]):
            ax.scatter(w[j],y+(j-1)*.22,s=40,color=co,label='Seed '+str(j))
        ax.scatter(w.mean(axis=1),y,marker='D',s=53,c=INK,edgecolors='white',lw=.8,label='Trung bình',zorder=6)
        ax.set(yticks=y,yticklabels=labs,ylim=(len(y)-.45,-.52),xlabel=unit)
        ax.set_title(title,loc='left')
        ax.grid(axis='x',color='#dde6ea',lw=.6)
    axes[0].legend(ncol=4,frameon=False,bbox_to_anchor=(0,.902),loc='upper left',bbox_transform=fig.transFigure)
    save(fig,'seed_consistency')
def orders(r):
    style()
    fig,ax=plt.subplots(figsize=(10,4.3))
    y=np.arange(len(r))
    ax.axvline(0,color='#91a4ae')
    a,b=r.delta_ppo_first,r.delta_partner_first
    ax.hlines(y,a,b,color='#ccdbe1',lw=4)
    for v,c,label,marker in [(a,GREEN,'PPO ở vị trí 1','o'),(b,ORANGE,'PPO ở vị trí 2','s')]:
        ax.scatter(v,y,color=c,label=label,s=76,marker=marker,zorder=4)
        for i,n in enumerate(v):
            right=n>=list(b if label.endswith('1') else a)[i]
            ax.text(n+(2 if right else -2),i,f'{n:+.1f}',color=c,ha='left' if right else 'right',va='center',weight='bold')
    ax.set(yticks=y,yticklabels=titles,ylim=(4.55,-.63),xlim=(-54,74),xlabel='PPO-BC trừ Self-play  ·  điểm đội trong 400 bước')
    ax.grid(axis='x',color='#e0e9ed')
    ax.legend(ncol=2,frameon=False,loc='lower left',bbox_to_anchor=(0,1))
    ax.set_title('Overcooked   /   Đổi vị trí có thể đảo chiều kết quả',loc='left',pad=42,fontsize=16)
    save(fig,'overcooked_player_order')
def mask(s):
    style()
    z=s.query('scope=="method+train_seed"').set_index(['method','train_seed'])
    fig,axes=plt.subplots(1,2,figsize=(10,4.3),sharey=True)
    fig.subplots_adjust(top=.72,wspace=.12)
    fig.text(.08,.96,'L3   /   Số lượt thắng trên 20 lượt mỗi seed huấn luyện',fontsize=15,weight='bold')
    for m,ax,name in zip(['self_play','ppo_bc'],axes,['PPO Self-play','PPO-BC']):
        for j,key,color,label in [(0,'intact_wins',GREEN,'Đủ thông tin'),(1,'masked_wins',ORANGE,'Che 6 đặc trưng đồng đội')]:
            b=ax.bar(np.arange(3)+(j-.5)*.36,z.loc[m][key],.34,color=color,label=label)
            ax.bar_label(b,padding=3)
        ax.set(xticks=range(3),xticklabels=['Seed 0','Seed 1','Seed 2'],ylim=(0,23),yticks=np.arange(0,21,5))
        ax.grid(axis='y',color='#dee9ef')
        ax.set_title(name,loc='left',pad=5)
    axes[0].legend(ncol=2,frameon=False,bbox_to_anchor=(.05,.935),loc='upper left',bbox_transform=fig.transFigure)
    save(fig,'partner_observation')
