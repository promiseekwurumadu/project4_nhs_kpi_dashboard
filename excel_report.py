# excel_report.py
# Generates a professionally formatted Excel report
# with multiple sheets, RAG colour coding, and
# executive-ready formatting
# This is the kind of output a senior analyst
# delivers to a board every month

import pandas as pd
import sqlite3
import os
from openpyxl import Workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment,
    Border, Side
)
from openpyxl.utils import get_column_letter
from datetime import datetime
from kpi_framework import KPI_FRAMEWORK, get_kpi_status

# ── COLOUR DEFINITIONS ────────────────────────────────────────────
# RAG = Red Amber Green — standard NHS reporting colour scheme
COLOURS = {
    'RED'           : 'FFD9D9',   # light red background
    'AMBER'         : 'FFF3CD',   # light amber background
    'GREEN'         : 'D9F0E8',   # light green background
    'HEADER_DARK'   : '003087',   # NHS dark blue
    'HEADER_LIGHT'  : '005EB8',   # NHS blue
    'SUBHEADER'     : 'E8F1FA',   # very light blue
    'WHITE'         : 'FFFFFF',
    'BORDER'        : 'CCCCCC'
}

def get_fill(colour_hex):
    """Creates a cell background fill from a hex colour code"""
    return PatternFill(
        start_color = colour_hex,
        end_color   = colour_hex,
        fill_type   = 'solid'
    )

def get_border():
    """Creates a thin border for cells"""
    thin = Side(style='thin', color=COLOURS['BORDER'])
    return Border(left=thin, right=thin, top=thin, bottom=thin)

def style_header_cell(cell, text, dark=True):
    """Styles a header cell — NHS blue background, white bold text"""
    cell.value      = text
    cell.fill       = get_fill(COLOURS['HEADER_DARK'] if dark else COLOURS['HEADER_LIGHT'])
    cell.font       = Font(bold=True, color='FFFFFF', size=11)
    cell.alignment  = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border     = get_border()

def style_rag_cell(cell, value, kpi_name):
    """
    Colours a cell based on RAG status
    Green = on target, Amber = warning, Red = critical
    """
    status  = get_kpi_status(kpi_name, value)
    colour  = COLOURS.get(status, COLOURS['WHITE'])
    cell.fill       = get_fill(colour)
    cell.value      = value
    cell.alignment  = Alignment(horizontal='center')
    cell.border     = get_border()
    cell.font       = Font(bold=(status == 'RED'))

def auto_width(ws):
    """Automatically adjusts column widths to fit content"""
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        ws.column_dimensions[col_letter].width = min(max_length + 4, 35)

def load_data():
    """Loads all data from our database"""
    conn = sqlite3.connect('nhs_kpi.db')

    # Full scorecard — one row per trust
    scorecard = pd.read_sql("""
        SELECT
            w.trust_name,
            w.region,
            w.trust_type,
            ROUND(AVG(w.vacancy_rate_pct), 1)       AS vacancy_rate,
            ROUND(AVG(w.nursing_vacancy_pct), 1)    AS nursing_vacancy_rate,
            ROUND(AVG(w.sickness_rate_pct), 1)      AS sickness_rate,
            ROUND(AVG(w.agency_rate_pct), 1)        AS agency_rate,
            ROUND(AVG(a.four_hour_target_pct), 1)   AS ae_performance,
            ROUND(AVG(b.occupancy_rate_pct), 1)     AS bed_occupancy,
            ROUND(AVG(b.avg_length_of_stay), 1)     AS avg_los,
            SUM(a.total_attendances)                AS total_ae_attendances
        FROM workforce w
        LEFT JOIN ae_performance a
               ON w.trust_name = a.trust_name
              AND w.period     = a.period
        LEFT JOIN bed_occupancy b
               ON w.trust_name = b.trust_name
              AND w.period     = b.period
        GROUP BY w.trust_name, w.region, w.trust_type
        ORDER BY w.region, w.trust_name
    """, conn)

    # Monthly trend
    trends = pd.read_sql("""
        SELECT
            w.period,
            ROUND(AVG(w.vacancy_rate_pct), 1)       AS avg_vacancy,
            ROUND(AVG(w.sickness_rate_pct), 1)      AS avg_sickness,
            ROUND(AVG(a.four_hour_target_pct), 1)   AS avg_ae,
            ROUND(AVG(b.occupancy_rate_pct), 1)     AS avg_occupancy
        FROM workforce w
        LEFT JOIN ae_performance a
               ON w.trust_name = a.trust_name
              AND w.period     = a.period
        LEFT JOIN bed_occupancy b
               ON w.trust_name = b.trust_name
              AND w.period     = b.period
        GROUP BY w.period
        ORDER BY w.period
    """, conn)

    # Regional summary
    regional = pd.read_sql("""
        SELECT
            w.region,
            COUNT(DISTINCT w.trust_name)            AS trusts,
            ROUND(AVG(w.vacancy_rate_pct), 1)       AS avg_vacancy,
            ROUND(AVG(w.sickness_rate_pct), 1)      AS avg_sickness,
            ROUND(AVG(a.four_hour_target_pct), 1)   AS avg_ae,
            ROUND(AVG(b.occupancy_rate_pct), 1)     AS avg_occupancy
        FROM workforce w
        LEFT JOIN ae_performance a
               ON w.trust_name = a.trust_name
              AND w.period     = a.period
        LEFT JOIN bed_occupancy b
               ON w.trust_name = b.trust_name
              AND w.period     = b.period
        GROUP BY w.region
        ORDER BY avg_ae ASC
    """, conn)

    conn.close()
    return scorecard, trends, regional

def build_executive_summary(wb, scorecard, regional):
    """
    Sheet 1 — Executive Summary
    What a CEO reads in 60 seconds
    High level numbers and RAG status only
    """
    ws = wb.create_sheet("Executive Summary", 0)

    # Title
    ws.merge_cells('A1:J1')
    title_cell          = ws['A1']
    title_cell.value    = 'NHS ORGANISATIONAL KPI DASHBOARD — EXECUTIVE SUMMARY'
    title_cell.font     = Font(bold=True, size=14, color='FFFFFF')
    title_cell.fill     = get_fill(COLOURS['HEADER_DARK'])
    title_cell.alignment= Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 30

    # Subtitle
    ws.merge_cells('A2:J2')
    sub                 = ws['A2']
    sub.value           = f'Reporting Period: Jan 2023 — Dec 2023  |  Generated: {datetime.now().strftime("%d %b %Y")}'
    sub.font            = Font(italic=True, size=10)
    sub.fill            = get_fill(COLOURS['SUBHEADER'])
    sub.alignment       = Alignment(horizontal='center')

    # KPI Framework legend
    ws['A4']            = 'RAG RATING KEY'
    ws['A4'].font       = Font(bold=True)

    for col, (label, colour, meaning) in enumerate([
        ('GREEN',  COLOURS['GREEN'],  'On target — no action required'),
        ('AMBER',  COLOURS['AMBER'],  'Approaching threshold — monitor closely'),
        ('RED',    COLOURS['RED'],    'Below threshold — immediate action required')
    ], start=2):
        cell            = ws.cell(row=4, column=col)
        cell.value      = f'{label}: {meaning}'
        cell.fill       = get_fill(colour)
        cell.border     = get_border()
        cell.font       = Font(bold=(label == 'RED'))

    # Regional summary table
    ws['A6']            = 'REGIONAL PERFORMANCE OVERVIEW'
    ws['A6'].font       = Font(bold=True, size=12)

    headers = [
        'Region', 'Trusts', 'Avg Vacancy %',
        'Avg Sickness %', 'A&E 4hr %', 'Bed Occupancy %'
    ]
    for col, header in enumerate(headers, start=1):
        style_header_cell(ws.cell(row=7, column=col), header)

    for row_idx, row in regional.iterrows():
        r = row_idx + 8
        ws.cell(r, 1).value     = row['region']
        ws.cell(r, 2).value     = row['trusts']

        style_rag_cell(ws.cell(r, 3), row['avg_vacancy'],  'Vacancy Rate')
        style_rag_cell(ws.cell(r, 4), row['avg_sickness'], 'Sickness Absence Rate')
        style_rag_cell(ws.cell(r, 5), row['avg_ae'],       'A&E 4 Hour Target')
        style_rag_cell(ws.cell(r, 6), row['avg_occupancy'],'Bed Occupancy Rate')

        for col in [1, 2]:
            ws.cell(r, col).border    = get_border()
            ws.cell(r, col).alignment = Alignment(horizontal='left')

    auto_width(ws)

def build_trust_scorecard(wb, scorecard):
    """
    Sheet 2 — Full Trust Scorecard
    One row per trust with RAG ratings on every KPI
    """
    ws = wb.create_sheet("Trust Scorecard")

    # Title
    ws.merge_cells('A1:K1')
    t           = ws['A1']
    t.value     = 'FULL TRUST KPI SCORECARD — 2023 ANNUAL AVERAGES'
    t.font      = Font(bold=True, size=13, color='FFFFFF')
    t.fill      = get_fill(COLOURS['HEADER_LIGHT'])
    t.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 28

    headers = [
        'Trust Name', 'Region', 'Type',
        'Vacancy %', 'Nursing Vacancy %', 'Sickness %', 'Agency %',
        'A&E 4hr %', 'Bed Occupancy %', 'Avg LoS (days)',
        'Total A&E Attendances'
    ]
    for col, header in enumerate(headers, start=1):
        style_header_cell(ws.cell(row=2, column=col), header, dark=False)

    ws.row_dimensions[2].height = 35

    for row_idx, row in scorecard.iterrows():
        r = row_idx + 3

        # Text columns
        for col, val in enumerate([
            row['trust_name'], row['region'], row['trust_type']
        ], start=1):
            cell            = ws.cell(r, col)
            cell.value      = val
            cell.border     = get_border()
            cell.alignment  = Alignment(horizontal='left', wrap_text=True)

        # RAG coloured columns
        style_rag_cell(ws.cell(r, 4),  row['vacancy_rate'],        'Vacancy Rate')
        style_rag_cell(ws.cell(r, 5),  row['nursing_vacancy_rate'], 'Nursing Vacancy Rate')
        style_rag_cell(ws.cell(r, 6),  row['sickness_rate'],        'Sickness Absence Rate')
        style_rag_cell(ws.cell(r, 7),  row['agency_rate'],          'Bank and Agency Staff Rate')
        style_rag_cell(ws.cell(r, 8),  row['ae_performance'],       'A&E 4 Hour Target')
        style_rag_cell(ws.cell(r, 9),  row['bed_occupancy'],        'Bed Occupancy Rate')
        style_rag_cell(ws.cell(r, 10), row['avg_los'],              'Average Length of Stay')

        # Volume — no RAG just formatted number
        vol_cell            = ws.cell(r, 11)
        vol_cell.value      = int(row['total_ae_attendances'])
        vol_cell.number_format = '#,##0'
        vol_cell.border     = get_border()
        vol_cell.alignment  = Alignment(horizontal='right')

        # Zebra stripe rows for readability
        if row_idx % 2 == 0:
            for col in range(1, 4):
                if ws.cell(r, col).fill.fgColor.rgb == '00000000':
                    ws.cell(r, col).fill = get_fill('F7F9FC')

    auto_width(ws)

def build_trends_sheet(wb, trends):
    """
    Sheet 3 — Monthly Trends
    Shows how performance has changed month by month
    """
    ws = wb.create_sheet("Monthly Trends")

    ws.merge_cells('A1:F1')
    t           = ws['A1']
    t.value     = 'MONTHLY NATIONAL PERFORMANCE TRENDS — 2023'
    t.font      = Font(bold=True, size=13, color='FFFFFF')
    t.fill      = get_fill(COLOURS['HEADER_DARK'])
    t.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 28

    headers = [
        'Month', 'Avg Vacancy %', 'Avg Sickness %',
        'Avg A&E 4hr %', 'Avg Bed Occupancy %', 'Trend Note'
    ]
    for col, header in enumerate(headers, start=1):
        style_header_cell(ws.cell(row=2, column=col), header, dark=False)

    for row_idx, row in trends.iterrows():
        r = row_idx + 3

        ws.cell(r, 1).value     = row['period']
        ws.cell(r, 1).border    = get_border()
        ws.cell(r, 1).alignment = Alignment(horizontal='center')

        style_rag_cell(ws.cell(r, 2), row['avg_vacancy'],   'Vacancy Rate')
        style_rag_cell(ws.cell(r, 3), row['avg_sickness'],  'Sickness Absence Rate')
        style_rag_cell(ws.cell(r, 4), row['avg_ae'],        'A&E 4 Hour Target')
        style_rag_cell(ws.cell(r, 5), row['avg_occupancy'], 'Bed Occupancy Rate')

        # Auto trend note
        note = ''
        if row['avg_ae'] < 80:
            note = '⚠ Winter pressure evident in A&E'
        elif row['avg_occupancy'] > 92:
            note = '⚠ Bed occupancy above warning threshold'
        elif row['avg_vacancy'] > 12:
            note = '⚠ Vacancy rate in critical zone'
        else:
            note = '✓ Performance within acceptable range'

        ws.cell(r, 6).value     = note
        ws.cell(r, 6).border    = get_border()
        ws.cell(r, 6).alignment = Alignment(horizontal='left')

    auto_width(ws)

def build_kpi_definitions(wb):
    """
    Sheet 4 — KPI Definitions
    Documents what every metric means and where thresholds come from
    This is data governance — essential for a standalone analyst role
    """
    ws = wb.create_sheet("KPI Definitions")

    ws.merge_cells('A1:G1')
    t           = ws['A1']
    t.value     = 'KPI FRAMEWORK DEFINITIONS & THRESHOLDS'
    t.font      = Font(bold=True, size=13, color='FFFFFF')
    t.fill      = get_fill(COLOURS['HEADER_DARK'])
    t.alignment = Alignment(horizontal='center', vertical='center')
    ws.row_dimensions[1].height = 28

    headers = [
        'KPI Name', 'Category', 'Unit',
        'Green Target', 'Amber Warning', 'Red Critical',
        'Why It Matters'
    ]
    for col, header in enumerate(headers, start=1):
        style_header_cell(ws.cell(row=2, column=col), header, dark=False)

    for row_idx, kpi in enumerate(KPI_FRAMEWORK):
        r = row_idx + 3
        direction = '↑ Higher better' if kpi['higher_is_good'] \
                    else '↓ Lower better'

        values = [
            kpi['name'],
            kpi['category'],
            f"{kpi['unit']} ({direction})",
            f"{kpi['target']}{kpi['unit']}",
            f"{kpi['warning']}{kpi['unit']}",
            f"{kpi['critical']}{kpi['unit']}",
            kpi['why_it_matters']
        ]
        colours_row = [
            None, None, None,
            COLOURS['GREEN'],
            COLOURS['AMBER'],
            COLOURS['RED'],
            None
        ]
        for col, (val, colour) in enumerate(
            zip(values, colours_row), start=1
        ):
            cell            = ws.cell(r, col)
            cell.value      = val
            cell.border     = get_border()
            cell.alignment  = Alignment(
                                horizontal='left',
                                vertical='top',
                                wrap_text=True
                               )
            if colour:
                cell.fill   = get_fill(colour)
                cell.font   = Font(bold=True)

        ws.row_dimensions[r].height = 45

    auto_width(ws)

def generate_excel_report():
    """Master function — builds the complete Excel report"""
    print("\n" + "="*55)
    print("  GENERATING EXECUTIVE EXCEL REPORT")
    print("="*55)

    print("  Loading data from database...")
    scorecard, trends, regional = load_data()

    print("  Building workbook...")
    wb = Workbook()
    wb.remove(wb.active)  # remove default empty sheet

    print("  Building Sheet 1: Executive Summary...")
    build_executive_summary(wb, scorecard, regional)

    print("  Building Sheet 2: Trust Scorecard...")
    build_trust_scorecard(wb, scorecard)

    print("  Building Sheet 3: Monthly Trends...")
    build_trends_sheet(wb, trends)

    print("  Building Sheet 4: KPI Definitions...")
    build_kpi_definitions(wb)

    filename = f'NHS_KPI_Report_{datetime.now().strftime("%Y%m%d")}.xlsx'
    wb.save(filename)

    size = os.path.getsize(filename) / 1024
    print(f"\n  Report saved: {filename} ({size:.1f} KB)")
    print(f"  Sheets created: 4")
    print(f"  Trusts covered: {len(scorecard)}")
    print("="*55)
    print("\n  Open the file in Excel to see the formatted report!")

if __name__ == '__main__':
    generate_excel_report()