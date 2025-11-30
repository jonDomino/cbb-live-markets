"""Plotting utilities for dashboard visualizations."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from config.books import get_live_book

def create_game_plot(df_game, event_id, away_team, home_team, closing_total):
    """
    Create a plot for a single game showing live line progression vs closing total.
    
    Parameters:
    - df_game: DataFrame with live line data for this game
    - event_id: Event ID
    - away_team: Away team name
    - home_team: Home team name
    - closing_total: Closing pregame total (can be None)
    
    Returns:
    - fig: matplotlib figure object
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Ensure data is sorted by minutes_into_game for proper plotting and shading
    df_game_sorted = df_game.sort_values('minutes_into_game').copy()
    
    # Get live book name from config
    live_book = get_live_book()
    
    # Plot total line over minutes into game
    ax.plot(
        df_game_sorted['minutes_into_game'], 
        df_game_sorted['total_line'],
        marker='o',
        linestyle='-',
        linewidth=2,
        markersize=3,
        color='#1f77b4',
        label=f'Live Total Line ({live_book})',
        zorder=3
    )
    
    # Add closing pregame total line if available
    if closing_total and not pd.isna(closing_total):
        x_min = df_game_sorted['minutes_into_game'].min()
        x_max = df_game_sorted['minutes_into_game'].max()
        
        # Draw closing total as red horizontal line
        ax.axhline(
            y=closing_total,
            color='red',
            linestyle='--',
            linewidth=2,
            label=f'Closing: {closing_total:.1f}',
            zorder=2
        )
        
        # Shade areas based on whether live line is above or below closing
        x_vals = df_game_sorted['minutes_into_game'].values
        live_line = df_game_sorted['total_line'].values
        closing_line = np.full_like(live_line, closing_total)
        
        # Shade area where live line is above closing (light red)
        # Use interpolate=True to ensure continuous shading without gaps
        mask_above = live_line > closing_total
        if mask_above.any():
            ax.fill_between(
                x_vals,
                closing_line,
                live_line,
                where=mask_above,
                interpolate=True,
                alpha=0.3,
                color='red',
                zorder=1
            )
        
        # Shade area where live line is below closing (light green)
        # Use interpolate=True to ensure continuous shading without gaps
        mask_below = live_line < closing_total
        if mask_below.any():
            ax.fill_between(
                x_vals,
                live_line,
                closing_line,
                where=mask_below,
                interpolate=True,
                alpha=0.3,
                color='green',
                zorder=1
            )
        
        # Calculate percentages (use original df_game for accurate counts)
        above_count = (df_game['total_line'] > closing_total).sum()
        below_count = (df_game['total_line'] < closing_total).sum()
        total_count = len(df_game)
        
        above_pct = (above_count / total_count) * 100 if total_count > 0 else 0
        below_pct = (below_count / total_count) * 100 if total_count > 0 else 0
        
        # Add percentage statistics as text box
        stats_text = f'{above_pct:.1f}% Above\n{below_pct:.1f}% Below'
        ax.text(0.02, 0.98, stats_text,
                transform=ax.transAxes,
                fontsize=9,
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
                fontweight='bold')
    
    # Customize the plot
    ax.set_xlabel('Minutes Into Game', fontsize=10)
    ax.set_ylabel('Total Line', fontsize=10)
    ax.set_title(f'{away_team} @ {home_team}\n(Event ID: {event_id})', 
                 fontsize=11, fontweight='bold')
    
    # Formatting
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_axisbelow(True)
    
    # Add legend
    ax.legend(loc='best', fontsize=8)
    
    # Ensure x-axis starts at 0
    ax.set_xlim(left=0)
    
    plt.tight_layout()
    
    return fig

