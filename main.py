import numpy as np
from complex_func import *
from map_func import *
import matplotlib.colors as mcolors

colors = mcolors.TABLEAU_COLORS
color_names = sorted(colors, key=lambda c: tuple(mcolors.rgb_to_hsv(mcolors.to_rgb(c))))


#Load the traces.
mocfe = np.load("hpc_cesar_mocfe.npy")
cns = np.load("hpc_exact_boxlib_cns_nospec_large.npy")
number_of_unique_IDs =1024 # true for both traces in this example. adjust accordingly.


group_points = [] #This will save the results.

#Generate main complexity results for cns trace
trace_c_dic = get_trace_complexity(trace=cns, number_of_unique_IDs=number_of_unique_IDs,comp_types='Main')
#print(trace_c_dic) to see all parts.
x, y = trace_c_dic['temporal'], trace_c_dic['non_temporal']
tot = int(100 * x * y)
color_to_use = mcolors.TABLEAU_COLORS[color_names[1]]#Just choose a color
group_points.append(group_scatter(x, y, tot, color_to_use, f'CNS', opacity=1))


#Generate main complexity results for MOCFE trace
trace_c_dic = get_trace_complexity(mocfe, number_of_unique_IDs=number_of_unique_IDs ,comp_types='Main')
x, y = trace_c_dic['temporal'], trace_c_dic['non_temporal']
tot = int(100 * x * y) #Rescale. Size is from 0 to 100. x*y is from 0 to 1.
color_to_use = mcolors.TABLEAU_COLORS[color_names[2]]#Just choose a color
group_points.append(group_scatter(x, y, tot, color_to_use, f'MOCFE', opacity=1))



####set up the figure.#############
marker_size_factor= 11 #adjust to change relative marker size in the map

fig = go.Figure(data=group_points[0:8],
                layout=layout)
fig.update_layout(
    margin=dict(l=1, r=1, t=1, b=1),
)
fig.update_yaxes(range=[0, 1.05], minallowed=0,maxallowed=1)
fig.update_yaxes(autorangeoptions=dict(clipmin=0, clipmax=1))
fig.update_xaxes(range=[0, 1.05], minallowed=0,maxallowed=1)
fig.update_xaxes(autorangeoptions=dict(clipmin=0,clipmax=1))
fig.update_layout(legend=dict(
    yanchor="bottom",
    y=0.01,
    xanchor="left",
    x=0.01
))

fig.update_layout(
    xaxis=dict(title=dict( font=dict(size=28)), tickfont=dict(size=23)),
    yaxis=dict(title=dict( font=dict(size=28)), tickfont=dict(size=23)),
    legend=dict(font=dict(size=26)) )


for index in range(len(fig.data)):
    fig.data[index].marker.size= math.sqrt(fig.data[index].marker.size)*marker_size_factor
#fig.write_image("compMapHPC.png")

fig.show()
