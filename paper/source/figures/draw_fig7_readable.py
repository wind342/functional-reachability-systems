"""Readable vector comparison of the three implemented historical paths.

Rendering only: values are supplied by the existing source-ledger builder.
"""
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

INK = '#172B3A'
GRAY = '#586773'
BLUE = '#0072B2'
ORANGE = '#B95400'
GREEN = '#007C61'


def render(rows, pdf_out: Path, png_out: Path):
    checks = []
    style = {'font.family': 'DejaVu Sans', 'font.size': 9,
             'mathtext.fontset': 'dejavusans', 'pdf.fonttype': 42,
             'svg.fonttype': 'none', 'axes.spines.top': False,
             'axes.spines.right': False, 'axes.labelcolor': INK,
             'xtick.labelsize': 8.5, 'ytick.labelsize': 9}
    with mpl.rc_context(style):
        fig = plt.figure(figsize=(7.15, 5.65), facecolor='white')
        diagrams = fig.add_axes([.035, .385, .93, .59])
        diagrams.set(xlim=(0, 12), ylim=(0, 3.75))
        diagrams.axis('off')

        def box(x, y, w, h, label, kind='source', size=9.4):
            edge, face = {'source': (GRAY, '#F4F6F8'),
                          'P': (BLUE, '#EDF6FC'),
                          'F': (GRAY, '#F4F6F8'),
                          'H': (ORANGE, '#FFF5EB'),
                          'out': (GRAY, 'white'),
                          'route': (GREEN, '#EDF8F4')}[kind]
            patch = FancyBboxPatch((x,y), w,h,
                                  boxstyle='round,pad=0.016,rounding_size=0.055',
                                  facecolor=face, edgecolor=edge,
                                  linewidth=1.1, zorder=3)
            diagrams.add_patch(patch)
            text = diagrams.text(x+w/2, y+h/2, label, ha='center', va='center',
                                 color=INK, fontsize=size, linespacing=1.4, zorder=4)
            checks.append((patch, text))

        def arrow(x1,x2,y):
            diagrams.add_patch(FancyArrowPatch((x1,y),(x2,y), arrowstyle='-|>',
                               mutation_scale=10, linewidth=1.2,
                               shrinkA=1, shrinkB=1, color=GRAY, zorder=1))

        titles = ['A   Fixed-distance transport', 'B   Complete-prefix mixing',
                  'C   Constraint-addressed lookup']
        notes = [r'Fixed offsets $2^j$; the same paired path is repeated.',
                 r'All prefix positions enter a normalized kernel mixture.',
                 r'Match the latest $x_s=x_t$, $s<t-1$; retrieve $r_t=h_{s+1}$.']
        inputs = ['Current and fixed-lag states\n'+r'$[h_t;h_{t-2^j}]$',
                  r'Prefix states $h_1,\ldots,h_t$',
                  'Current and retrieved states\n'+r'$[h_t;r_t]$']
        fs = [r'$F$'+'\nFixed nonlinearity', r'$F$'+'\nKernel prefix sums',
              r'$F$'+'\nFixed nonlinearity']
        for i, row in enumerate(rows):
            top = 3.57 - 1.25*i
            diagrams.text(0, top, titles[i], fontsize=10, fontweight='bold',
                          va='center', color=INK)
            diagrams.text(12,top,f"{row['pass_count']}/{row['seed_count']} seeds pass",
                          ha='right', va='center', fontsize=9.5,
                          color=GREEN if i==2 else GRAY, fontweight='bold')
            y=top-.69
            box(.02,y,3.50,.44,inputs[i], 'route' if i==2 else 'source', size=9.1)
            box(3.95,y,.83,.44,r'$P$', 'P', size=13)
            box(5.21,y,2.32,.44,fs[i], 'F', size=8.9)
            box(7.96,y,.83,.44,r'$H$', 'H', size=13)
            box(9.22,y,2.75,.44,r'$\widetilde h_t=h_t+\Delta h_t$', 'out', size=10.1)
            for x1,x2 in [(3.56,3.91),(4.82,5.17),(7.57,7.92),(8.83,9.18)]:
                arrow(x1,x2,y+.22)
            diagrams.text(.02,top-.96,notes[i], fontsize=9, color=GRAY, va='center')
            if i<2:
                diagrams.plot([0,12],[top-1.10]*2,color='#DCE3E9',linewidth=.75)

        fig.text(.035,.359,'D   Population readout: historical path versus its local control',
                 fontsize=9.6,fontweight='bold',color=INK,va='center')
        ax=fig.add_axes([.255,.095,.68,.205])
        names=['Fixed distance','Complete-prefix mix','Constraint-addressed']
        values=[float(row['delta_test_bpb']) for row in rows]
        ax.axvline(0,color=GRAY,linewidth=1,linestyle=(0,(4,3)),zorder=1)
        for y,value,color,marker in zip([2,1,0],values,[BLUE,ORANGE,GREEN],['o','X','s']):
            ax.hlines(y,min(0,value),max(0,value),color=color,linewidth=2,zorder=2)
            ax.scatter(value,y,s=40,color=color,marker=marker,zorder=3)
            # Labels have a separate vertical lane above their points.
            ax.annotate(f'{value:+.4f}',(value,y),xytext=(0,9),textcoords='offset points',
                        ha='center',va='bottom',fontsize=9,color=INK,
                        fontweight='bold' if y==0 else 'normal',
                        bbox={'facecolor':'white','edgecolor':'none','pad':.3})
        ax.set_yticks([2,1,0],names)
        ax.set_ylim(-.40,2.80)
        ax.set_xlim(-.050,.012)
        ax.set_xticks([-.05,-.04,-.03,-.02,-.01,0,.01])
        ax.set_xlabel(r'Median test $\Delta$BPB (historical $-$ local); lower is better',
                      fontsize=9,labelpad=7)
        ax.grid(axis='x',color='#DDE3E9',linewidth=.7)
        ax.tick_params(axis='y',length=0,pad=8)
        fig.canvas.draw()
        renderer=fig.canvas.get_renderer()
        for patch,text in checks:
            outer=patch.get_window_extent(renderer)
            inner=text.get_window_extent(renderer)
            assert outer.contains(inner.x0,inner.y0) and outer.contains(inner.x1,inner.y1), text.get_text()
        fig.savefig(pdf_out,facecolor='white')
        fig.savefig(png_out,dpi=300,facecolor='white')
        fig.savefig(pdf_out.with_suffix('.svg'),facecolor='white')
        report={'status':'PASS','size_inches':[7.15,5.65],
                'boxed_labels_checked':len(checks),'rendering':'Matplotlib vector paths and embedded text',
                'data_changed':False,'layout':'Three full-width architecture rows and one quantitative panel',
                'notes':'P and H are trainable maps; F is fixed. B accumulates within F. C uses a prior-token address.'}
        pdf_out.with_name('fig7_layout_check.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
        plt.close(fig)

