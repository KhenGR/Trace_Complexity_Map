import plotly.graph_objects as go

#Two helper function for plot settings.

layout = go.Layout(
        xaxis=dict(range=[0, 1]),  # Set x-axis limits: [min, max]
        yaxis=dict(range=[0, 1]),  # Set y-axis limits: [min, max]
        #title=f"trace: {trace_names[trace_id_to_import]}",
        xaxis_title="Temporal complexity",
        yaxis_title="Non-temporal complexity",
        width=600,  # Optional: Set plot width
        height=600,  # Optional: Set plot height
        xaxis_scaleanchor="y"  # Link the scaling of x and y axes
    )
def group_scatter(x_i,y_i,tot_i,c_i,name,opacity = 1):
    return go.Scatter(
        x=[x_i], y=[y_i],
        mode='markers',
    name=name,
    marker=dict(
       opacity= opacity ,
        size=[tot_i],
        color=c_i,
        sizemode='area',
        #sizeref=2.*max(tot)/(40.**2),
        sizemin=4,
    ),
        marker_size=tot_i)
