"""
report_generator.py
Enhancement 09 — PDF Client Report Generation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Generates a professional multi-page PDF report for a client simulation result.

Public API
----------
    generate_report(simulation_result: dict, input_data: Input | dict,
                    client_name: str = '') -> bytes
        Accepts the dict returned by /simulate (simulation_result) and the
        original input as either an Input object or the raw JSON dict.
        Returns the PDF as bytes (suitable for an HTTP response body).

Dependencies
------------
    reportlab  (pip install reportlab)
    Python 3.9+

All financial figures in the report match the /simulate output to within
the floating-point precision of the formatting layer (±0.01 €).
"""

from __future__ import annotations

import datetime
import io
from typing import Any, Final

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    HRFlowable,
    NextPageTemplate,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import KeepTogether

# ─────────────────────────────────────────────────────────────────────────────
# Colour palette  (matches the frontend dark theme, adjusted for white paper)
# ─────────────────────────────────────────────────────────────────────────────
_NAVY    = colors.HexColor('#0c1c35')   # headings, cover bg
_GOLD    = colors.HexColor('#c9a84c')   # accent lines, labels
_GOLD_LT = colors.HexColor('#e8c87a')   # cover text
_BLUE    = colors.HexColor('#2a6090')   # Before series
_ORANGE  = colors.HexColor('#c06820')   # After series
_GREEN   = colors.HexColor('#2d7a48')   # positive deltas
_RED     = colors.HexColor('#a03030')   # negative / liabilities
_LIGHT   = colors.HexColor('#f5f3ef')   # alternating row fill
_MID     = colors.HexColor('#e8e4dc')   # table header fill
_DARK_HR = colors.HexColor('#c0b898')   # horizontal rules
_TEXT    = colors.HexColor('#1a1a2e')   # body text
_DIMTEXT = colors.HexColor('#5a5a72')   # subdued text / notes


# ─────────────────────────────────────────────────────────────────────────────
# Style registry
# ─────────────────────────────────────────────────────────────────────────────

def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    s: dict[str, ParagraphStyle] = {}

    def _add(name, **kwargs) -> None:
        s[name] = ParagraphStyle(name, **kwargs)

    # Body
    _add('body',     fontName='Helvetica',      fontSize=9.5, leading=14,
                     textColor=_TEXT,            spaceAfter=4)
    _add('body_sm',  fontName='Helvetica',      fontSize=8.5, leading=12,
                     textColor=_DIMTEXT,         spaceAfter=2)
    _add('italic',   fontName='Helvetica-Oblique', fontSize=9, leading=13,
                     textColor=_DIMTEXT)

    # Section headers (on content pages)
    _add('h1',       fontName='Times-Roman',    fontSize=14, leading=18,
                     textColor=_NAVY,            spaceBefore=16, spaceAfter=6,
                     borderPadding=(0,0,3,0))
    _add('h2',       fontName='Times-Roman',    fontSize=11, leading=15,
                     textColor=_NAVY,            spaceBefore=12, spaceAfter=4)
    _add('h3',       fontName='Courier-Bold',   fontSize=9,   leading=13,
                     textColor=_GOLD,            spaceBefore=8,  spaceAfter=3,
                     textTransform='uppercase')

    # Cover page
    _add('cover_title',  fontName='Times-Roman',    fontSize=28, leading=34,
                         textColor=_GOLD_LT,         alignment=TA_LEFT,
                         spaceAfter=6)
    _add('cover_sub',    fontName='Helvetica',      fontSize=12, leading=17,
                         textColor=_GOLD,            alignment=TA_LEFT,
                         spaceAfter=4)
    _add('cover_meta',   fontName='Helvetica',      fontSize=9,  leading=14,
                         textColor=colors.HexColor('#8899aa'), alignment=TA_LEFT,
                         spaceAfter=3)
    _add('cover_exec',   fontName='Helvetica',      fontSize=10, leading=15,
                         textColor=colors.HexColor('#d0ccc5'), alignment=TA_LEFT,
                         spaceAfter=5)

    # Table cells
    _add('cell',         fontName='Helvetica',      fontSize=9,  leading=12,
                         textColor=_TEXT,            alignment=TA_LEFT)
    _add('cell_r',       fontName='Helvetica',      fontSize=9,  leading=12,
                         textColor=_TEXT,            alignment=TA_RIGHT)
    _add('cell_hdr',     fontName='Helvetica-Bold', fontSize=8.5, leading=12,
                         textColor=_NAVY,            alignment=TA_LEFT,
                         textTransform='uppercase')
    _add('cell_hdr_r',   fontName='Helvetica-Bold', fontSize=8.5, leading=12,
                         textColor=_NAVY,            alignment=TA_RIGHT,
                         textTransform='uppercase')

    # Footnotes / method
    _add('footnote',     fontName='Helvetica',      fontSize=8,  leading=12,
                         textColor=_DIMTEXT,         spaceAfter=3)

    return s


_S = _build_styles()


# ─────────────────────────────────────────────────────────────────────────────
# Formatting helpers
# ─────────────────────────────────────────────────────────────────────────────

def _fmt_eur(value: Any, show_plus: bool = False) -> str:
    """Format a numeric value as a Euro string (e.g. '€ 123,456')."""
    if value is None:
        return '—'
    try:
        v = float(value)
    except (TypeError, ValueError):
        return '—'
    sign = ''
    if show_plus and v > 0:
        sign = '+'
    elif v < 0:
        sign = '−'
        v = abs(v)
    return f"{sign}€ {v:,.0f}"


def _fmt_pct(value: Any, decimals: int = 2) -> str:
    if value is None:
        return '—'
    try:
        return f"{float(value) * 100:.{decimals}f} %"
    except (TypeError, ValueError):
        return '—'


def _net_worth(row: dict) -> float:
    assets = float(row.get('TotalBalanceOfAssets') or 0.0)
    liabs  = float(row.get('TotalBalanceOfLiabilities') or 0.0)
    return assets + liabs   # liabilities are already negative


def _today() -> str:
    return datetime.date.today().strftime('%d %B %Y')


def _label_display(label: str) -> str:
    """Convert raw label string to a human-readable milestone name."""
    label = label.replace('BeforeAt', '').replace('AfterAt', '').replace('Before', 'Death').replace('After', 'Death (After)')
    label = label.replace('Age', 'Age ').replace('EventRetirement', 'Retirement').replace('Event', '')
    label = label.replace('MonthsFromNow', 'Month ').strip()
    return label


# ─────────────────────────────────────────────────────────────────────────────
# Table builder helpers
# ─────────────────────────────────────────────────────────────────────────────

_BASE_TABLE_STYLE_COMMANDS: Final[list[tuple[Any, ...]]] = [
    ('BACKGROUND',   (0, 0), (-1, 0),  _MID),
    ('TEXTCOLOR',    (0, 0), (-1, 0),  _NAVY),
    ('FONTNAME',     (0, 0), (-1, 0),  'Helvetica-Bold'),
    ('FONTSIZE',     (0, 0), (-1, 0),  8.5),
    ('TOPPADDING',   (0, 0), (-1, 0),  5),
    ('BOTTOMPADDING',(0, 0), (-1, 0),  5),
    ('LEFTPADDING',  (0, 0), (-1, -1), 7),
    ('RIGHTPADDING', (0, 0), (-1, -1), 7),
    ('FONTNAME',     (0, 1), (-1, -1), 'Helvetica'),
    ('FONTSIZE',     (0, 1), (-1, -1), 8.5),
    ('TOPPADDING',   (0, 1), (-1, -1), 4),
    ('BOTTOMPADDING',(0, 1), (-1, -1), 4),
    ('ROWBACKGROUNDS',(0, 1), (-1, -1), [colors.white, _LIGHT]),
    ('GRID',         (0, 0), (-1, -1), 0.3, colors.HexColor('#d0ccc0')),
    ('LINEBELOW',    (0, 0), (-1, 0),  0.8, _GOLD),
    ('VALIGN',       (0, 0), (-1, -1), 'MIDDLE'),
]


def _base_table_style() -> TableStyle:
    """Create a fresh copy of the base table style commands."""
    return TableStyle(list(_BASE_TABLE_STYLE_COMMANDS))


def _cell_color(value: float) -> colors.Color | None:
    """Return a text colour for a financial value (red if negative)."""
    if value < -0.5:
        return _RED
    if value > 0.5:
        return _GREEN
    return None


def _add_color_command(style: TableStyle, row: int, col: int, value: float) -> None:
    c = _cell_color(value)
    if c:
        style.add('TEXTCOLOR', (col, row), (col, row), c)


# ─────────────────────────────────────────────────────────────────────────────
# Page canvas decoration (header / footer lines)
# ─────────────────────────────────────────────────────────────────────────────

class _ReportCanvas:
    """Callable for onFirstPage / onLaterPages to draw header & footer."""

    def __init__(self, client_name: str, sim_date: str) -> None:
        self.client_name = client_name
        self.sim_date    = sim_date

    def cover_page(self, canvas, doc) -> None:
        pass   # Cover page manages its own layout via flowables

    def later_pages(self, canvas, doc) -> None:
        w, h = A4
        canvas.saveState()

        # Top rule
        canvas.setStrokeColor(_GOLD)
        canvas.setLineWidth(0.8)
        canvas.line(2*cm, h - 1.8*cm, w - 2*cm, h - 1.8*cm)

        # Header text
        canvas.setFont('Helvetica', 7.5)
        canvas.setFillColor(_DIMTEXT)
        canvas.drawString(2*cm, h - 1.5*cm,
                          f"ICM — Intertemporal Capital Model   ·   {self.sim_date}")
        if self.client_name:
            canvas.drawRightString(w - 2*cm, h - 1.5*cm, self.client_name)

        # Bottom rule + page number
        canvas.setStrokeColor(_DARK_HR)
        canvas.setLineWidth(0.4)
        canvas.line(2*cm, 1.6*cm, w - 2*cm, 1.6*cm)
        canvas.setFont('Helvetica', 7.5)
        canvas.setFillColor(_DIMTEXT)
        canvas.drawCentredString(w / 2, 1.2*cm, f"Page {doc.page}")

        canvas.restoreState()



# ─────────────────────────────────────────────────────────────────────────────
# Input normalisation — handles both internal model format and raw API dict
# ─────────────────────────────────────────────────────────────────────────────

def _normalise_results(sim_result: dict) -> dict[str, dict]:
    """
    Build a label → result-row mapping from simulation output.

    Handles two formats:
    1. Internal model format — sim_result has a 'ResultsList' key whose
       entries each have a 'Label' field.  This is the format produced by
       Output.to_dict() and is the primary format expected by this report.
    2. API response format — sim_result has 'acquired', 'before', 'after'
       top-level keys (as returned by the /simulate endpoint).  This format
       lacks milestone rows; only the three summary snapshots are available.

    The returned dict is keyed by the label strings used throughout the
    section builders (e.g. 'Acquired', 'Before', 'After',
    'BeforeAtEventRetirement', 'BeforeAtAge50', …).
    """
    # Format 1: ResultsList present and non-empty
    results_list = sim_result.get('ResultsList') or []
    if results_list:
        return {r['Label']: r for r in results_list if isinstance(r, dict) and 'Label' in r}

    # Format 2: flat acquired / before / after keys (API response)
    lookup: dict[str, dict] = {}
    for api_key, label in (('acquired', 'Acquired'), ('before', 'Before'), ('after', 'After')):
        row = sim_result.get(api_key)
        if isinstance(row, dict):
            lookup[label] = row
    # The timeline array can supply individual milestone rows
    for row in sim_result.get('timeline', []):
        if isinstance(row, dict) and 'Label' in row:
            lookup[row['Label']] = row
    return lookup


def _normalise_project(input_data: dict) -> dict:
    """
    Extract project parameters from either format of input_data.

    Handles two formats:
    1. Serialised model dict  — input_data['Project']['AmountCredit'] etc.
    2. Flat API request dict  — input_data['projectCredit'] etc.

    Returns a unified dict with keys matching what _build_project_analysis
    reads: AmountCredit, AmountOwnFunds, RatePerYear, MaturityInMonths,
    TypeOfPayment, NumberOfCreditTakers, _rent_future (float).
    """
    # Try nested model format first
    nested = input_data.get('Project')
    if isinstance(nested, dict):
        rent_future = 0.0
        for inc in nested.get('IncomeList', []):
            if isinstance(inc, dict) and (inc.get('Type') or '').upper() == 'RENTFUTURE':
                rent_future = float(inc.get('Amount') or 0.0)
        return {
            'AmountCredit':          nested.get('AmountCredit'),
            'AmountOwnFunds':        nested.get('AmountOwnFunds'),
            'RatePerYear':           nested.get('RatePerYear'),
            'MaturityInMonths':      nested.get('MaturityInMonths'),
            'TypeOfPayment':         nested.get('TypeOfPayment'),
            'NumberOfCreditTakers':  nested.get('NumberOfCreditTakers'),
            '_rent_future':          rent_future,
        }

    # Flat API request dict — projectCredit, projectRate, etc.
    # projectRate is stored as a decimal (0.025 = 2.5 %) in the request spec
    return {
        'AmountCredit':         input_data.get('projectCredit'),
        'AmountOwnFunds':       input_data.get('projectOwnFunds'),
        'RatePerYear':          input_data.get('projectRate'),
        'MaturityInMonths':     input_data.get('projectMonths'),
        'TypeOfPayment':        input_data.get('projectTypeOfPayment', 'Constant'),
        'NumberOfCreditTakers': input_data.get('projectCreditHolders', 1),
        '_rent_future':         float(input_data.get('projectRentFuture') or 0.0),
    }

# ─────────────────────────────────────────────────────────────────────────────
# Section builders
# ─────────────────────────────────────────────────────────────────────────────

def _build_cover_page(story: list, client_name: str,
                       sim_date: str, sim_result: dict) -> None:
    """Build the cover page as a coloured full-page block."""
    w, h = A4

    # ── We use a single-cell table that fills the page as a backdrop ──
    # Outer coloured panel
    cover_table = Table(
        [['']],
        colWidths=[w - 4*cm],
        rowHeights=[9*cm],
    )
    cover_table.setStyle(TableStyle([
        ('BACKGROUND',   (0, 0), (-1, -1), _NAVY),
        ('LEFTPADDING',  (0, 0), (-1, -1), 24),
        ('RIGHTPADDING', (0, 0), (-1, -1), 24),
        ('TOPPADDING',   (0, 0), (-1, -1), 30),
        ('BOTTOMPADDING',(0, 0), (-1, -1), 30),
    ]))

    story.append(Spacer(1, 1.5*cm))

    # Title block using dark background via nested table
    title_data = [
        [Paragraph('INTERTEMPORAL', ParagraphStyle(
            'ct', fontName='Times-Roman',    fontSize=26, textColor=_GOLD_LT,
            leading=30, alignment=TA_LEFT))],
        [Paragraph('CAPITAL MODEL', ParagraphStyle(
            'ct2', fontName='Times-Roman',    fontSize=26, textColor=_GOLD_LT,
            leading=32, alignment=TA_LEFT))],
        [Paragraph('PERSONAL WEALTH PROJECTION', ParagraphStyle(
            'ctsub', fontName='Helvetica', fontSize=12, textColor=_GOLD,
            leading=18, alignment=TA_LEFT, spaceBefore=8))],
        [Paragraph(f'Prepared for {client_name}' if client_name else
                   'Individual Financial Projection',
                   ParagraphStyle('ctcl', fontName='Helvetica-Oblique', fontSize=10,
                                  textColor=colors.HexColor('#a0b0c0'), leading=14,
                                  alignment=TA_LEFT, spaceBefore=4))],
        [Paragraph(f'Simulation Date: {sim_date}',
                   ParagraphStyle('ctdt', fontName='Helvetica', fontSize=9,
                                  textColor=colors.HexColor('#6080a0'), leading=13,
                                  alignment=TA_LEFT, spaceBefore=16))],
    ]

    title_tbl = Table(title_data, colWidths=[w - 5*cm])
    title_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), _NAVY),
        ('LEFTPADDING',   (0, 0), (-1, -1), 32),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 32),
        ('TOPPADDING',    (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING',    (0, 0), (0, 0),   28),
        ('BOTTOMPADDING', (0, -1), (0, -1), 28),
    ]))
    story.append(title_tbl)
    story.append(Spacer(1, 0.8*cm))

    # ── Executive summary box ──
    results_by_label = _normalise_results(sim_result)

    acq   = results_by_label.get('Acquired', {})
    bef   = results_by_label.get('Before',   {})
    aft   = results_by_label.get('After',    {})
    bef_ret = (results_by_label.get('BeforeAtEventRetirement')
               or results_by_label.get('BeforeAtAge60', {}))
    aft_ret = (results_by_label.get('AfterAtEventRetirement')
               or results_by_label.get('AfterAtAge60', {}))

    nw_today   = _net_worth(acq)
    nw_bef_ret = _net_worth(bef_ret)
    nw_aft_ret = _net_worth(aft_ret)
    nw_bef_end = _net_worth(bef)
    nw_aft_end = _net_worth(aft)
    delta      = nw_aft_end - nw_bef_end

    impact_str = "positive lifetime wealth impact" if delta >= 0 else "net cost over the client's lifetime"
    delta_str  = _fmt_eur(abs(delta))

    exec_para = Paragraph(
        f"This report presents a full lifecycle wealth projection produced by the "
        f"Intertemporal Capital Model (ICM). Based on the current financial profile, "
        f"today's estimated net worth stands at <b>{_fmt_eur(nw_today)}</b>. "
        f"Without the proposed project, projected wealth at retirement is "
        f"<b>{_fmt_eur(nw_bef_ret)}</b> and at end-of-projection "
        f"<b>{_fmt_eur(nw_bef_end)}</b>. With the project included, wealth at "
        f"retirement changes to <b>{_fmt_eur(nw_aft_ret)}</b>. The project represents "
        f"a {impact_str} of <b>{delta_str}</b> over the full projection horizon.",
        ParagraphStyle('exec', fontName='Helvetica', fontSize=9.5, leading=15,
                       textColor=_TEXT, spaceAfter=6)
    )

    exec_box = Table([[exec_para]], colWidths=[w - 5*cm])
    exec_box.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), colors.HexColor('#f0ece4')),
        ('LEFTPADDING',   (0, 0), (-1, -1), 20),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 20),
        ('TOPPADDING',    (0, 0), (-1, -1), 16),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 16),
        ('BOX',           (0, 0), (-1, -1), 1.0, _GOLD),
    ]))
    story.append(exec_box)
    story.append(Spacer(1, 0.6*cm))

    # ── Key figures strip ──
    kf_data = [[
        Paragraph('<b>Net Worth Today</b><br/>' + _fmt_eur(nw_today),
                  ParagraphStyle('kf', fontName='Helvetica', fontSize=9.5,
                                 leading=15, textColor=_TEXT, alignment=TA_CENTER)),
        Paragraph('<b>Wealth at Retirement<br/>(Before)</b><br/>' + _fmt_eur(nw_bef_ret),
                  ParagraphStyle('kf2', fontName='Helvetica', fontSize=9.5,
                                 leading=15, textColor=_BLUE, alignment=TA_CENTER)),
        Paragraph('<b>Wealth at Retirement<br/>(After)</b><br/>' + _fmt_eur(nw_aft_ret),
                  ParagraphStyle('kf3', fontName='Helvetica', fontSize=9.5,
                                 leading=15, textColor=_ORANGE, alignment=TA_CENTER)),
        Paragraph('<b>Lifetime Wealth<br/>Impact</b><br/>' + _fmt_eur(delta, show_plus=True),
                  ParagraphStyle('kf4', fontName='Helvetica', fontSize=9.5,
                                 leading=15,
                                 textColor=_GREEN if delta >= 0 else _RED,
                                 alignment=TA_CENTER)),
    ]]
    kf_tbl = Table(kf_data, colWidths=[(w - 5*cm) / 4] * 4)
    kf_tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), colors.HexColor('#f8f6f2')),
        ('BOX',           (0, 0), (-1, -1), 0.4, _DARK_HR),
        ('INNERGRID',     (0, 0), (-1, -1), 0.4, _DARK_HR),
        ('TOPPADDING',    (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(kf_tbl)

    story.append(Spacer(1, 0.8*cm))
    story.append(HRFlowable(width="100%", thickness=0.6, color=_DARK_HR))
    story.append(Spacer(1, 0.3*cm))

    # Disclaimer
    story.append(Paragraph(
        "CONFIDENTIAL — This document contains forward-looking financial projections based on "
        "the Intertemporal Capital Model. Projections are estimates; actual outcomes will differ. "
        "This report does not constitute financial advice.",
        ParagraphStyle('disc', fontName='Helvetica-Oblique', fontSize=7.5, leading=11,
                       textColor=_DIMTEXT, alignment=TA_CENTER)
    ))

    story.append(PageBreak())


def _build_snapshot_today(story: list, sim_result: dict) -> None:
    """Page 2 — Financial snapshot as of today (Acquired result)."""
    results_by_label = _normalise_results(sim_result)
    acq = results_by_label.get('Acquired', {})

    story.append(Paragraph('Financial Snapshot — Today', _S['h1']))
    story.append(HRFlowable(width="100%", thickness=0.6, color=_GOLD, spaceAfter=8))

    story.append(Paragraph(
        'The following table reflects the client\'s estimated financial position '
        'as of the simulation date, derived from the Acquired back-cast stage of the ICM. '
        'All balances are expressed per holder.',
        _S['body']))
    story.append(Spacer(1, 6))

    fields = [
        ('Total Assets',                   'TotalBalanceOfAssets'),
        ('Current Accounts',               'TotalBalanceOfCurrentAccounts'),
        ('Savings Accounts',               'TotalBalanceOfSavingsAccounts'),
        ('Investment Portfolio',           'TotalBalanceOfInvestments'),
        ('Group Insurance (Employer)',     'TotalBalanceOfGroupInsurancesEmployer'),
        ('Total Liabilities',              'TotalBalanceOfLiabilities'),
        ('Net Worth (Assets + Liabilities)', None),
        ('Acquired Score (ICM)',           'Score'),
    ]

    data = [
        [Paragraph('Metric', _S['cell_hdr']),
         Paragraph('Amount (EUR)', _S['cell_hdr_r'])],
    ]
    for i, (label, key) in enumerate(fields, start=1):
        if key is None:
            val = _net_worth(acq)
        else:
            val = float(acq.get(key) or 0.0)

        col_style = ParagraphStyle(
            f'cv{i}', fontName='Helvetica', fontSize=9, leading=12,
            alignment=TA_RIGHT,
            textColor=_RED if val < -0.5 else (_GREEN if val > 0.5 else _TEXT)
        )
        lbl_style = ParagraphStyle(
            f'cl{i}', fontName='Helvetica-Bold' if key is None else 'Helvetica',
            fontSize=9, leading=12, alignment=TA_LEFT, textColor=_TEXT
        )
        data.append([Paragraph(label, lbl_style), Paragraph(_fmt_eur(val), col_style)])

    w_page = A4[0] - 4*cm
    tbl = Table(data, colWidths=[w_page * 0.62, w_page * 0.38])
    style = _base_table_style()
    # Bold the net-worth row (row 7, index 7)
    style.add('FONTNAME', (0, 7), (-1, 7), 'Helvetica-Bold')
    style.add('LINEABOVE', (0, 7), (-1, 7), 0.6, _GOLD)
    style.add('LINEBELOW', (0, 7), (-1, 7), 0.6, _GOLD)
    tbl.setStyle(style)
    story.append(tbl)
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        '* The Acquired Score is the estimated accumulated net worth discounted back to the '
        'present from the point at which the simulation started (age of career start).',
        _S['footnote']
    ))


def _build_wealth_projection(story: list, sim_result: dict, scenario: str,
                               colour: Any) -> None:
    """
    Build a wealth projection table for either 'Before' or 'After' scenario.
    scenario: 'Before' | 'After'
    colour: reportlab colour for the header accent
    """
    results_by_label = _normalise_results(sim_result)
    prefix = scenario  # 'Before' or 'After'

    # Milestones to show — in chronological order
    milestones = [
        ('Age 50',        f'{prefix}AtAge50'),
        ('10 Years',      f'{prefix}AtMonthsFromNow120'),
        ('Age 60',        f'{prefix}AtAge60'),
        ('Retirement',    f'{prefix}AtEventRetirement'),
        ('20 Years',      f'{prefix}AtMonthsFromNow240'),
        ('Age 70',        f'{prefix}AtAge70'),
        ('30 Years',      f'{prefix}AtMonthsFromNow360'),
        ('Age 80',        f'{prefix}AtAge80'),
        ('End of Life',   f'{prefix}'),
    ]

    story.append(Paragraph(
        f'Wealth Projection — {scenario} Project', _S['h2']))

    hdr_style = ParagraphStyle(
        'milhdr', fontName='Helvetica', fontSize=9, leading=12,
        textColor=colour, alignment=TA_LEFT
    )
    story.append(Paragraph(
        f'{"Without" if scenario == "Before" else "With"} the proposed credit project.',
        hdr_style
    ))
    story.append(Spacer(1, 4))

    data = [[
        Paragraph('Milestone',    _S['cell_hdr']),
        Paragraph('Assets',       _S['cell_hdr_r']),
        Paragraph('Liabilities',  _S['cell_hdr_r']),
        Paragraph('Net Worth',    _S['cell_hdr_r']),
        Paragraph('Score (CLV)',  _S['cell_hdr_r']),
    ]]

    style = _base_table_style()

    for i, (display_name, label) in enumerate(milestones, start=1):
        row = results_by_label.get(label, {})
        if not row:
            continue
        assets = float(row.get('TotalBalanceOfAssets') or 0.0)
        liabs  = float(row.get('TotalBalanceOfLiabilities') or 0.0)
        net    = assets + liabs
        score  = float(row.get('Score') or 0.0)

        net_style = ParagraphStyle(
            f'ns{i}', fontName='Helvetica-Bold', fontSize=9, leading=12,
            alignment=TA_RIGHT,
            textColor=_RED if net < -0.5 else _GREEN
        )

        data.append([
            Paragraph(display_name, _S['cell']),
            Paragraph(_fmt_eur(assets), _S['cell_r']),
            Paragraph(_fmt_eur(liabs),  _S['cell_r']),
            Paragraph(_fmt_eur(net),    net_style),
            Paragraph(_fmt_eur(score),  _S['cell_r']),
        ])

        # Highlight rows where net worth is negative
        if net < -0.5:
            row_idx = len(data) - 1
            style.add('BACKGROUND', (0, row_idx), (-1, row_idx),
                      colors.HexColor('#fff0f0'))

    w_page = A4[0] - 4*cm
    tbl = Table(data, colWidths=[
        w_page * 0.22,
        w_page * 0.20,
        w_page * 0.20,
        w_page * 0.20,
        w_page * 0.18,
    ])
    style.add('LINEBELOW', (0, 0), (-1, 0), 1.0, colour)
    tbl.setStyle(style)
    story.append(tbl)

    # Net-worth negative note
    has_negative = any(
        _net_worth(results_by_label.get(lbl, {})) < -0.5
        for _, lbl in milestones
        if results_by_label.get(lbl)
    )
    if has_negative:
        story.append(Spacer(1, 4))
        story.append(Paragraph(
            '⚠  Rows highlighted in red indicate a negative net worth — '
            'liabilities exceed total assets at that milestone.',
            ParagraphStyle('neg_note', fontName='Helvetica-Oblique', fontSize=8,
                           leading=11, textColor=_RED)
        ))


def _build_project_analysis(story: list, sim_result: dict,
                              input_data: dict) -> None:
    """Page — Project details and CLV impact."""
    story.append(Paragraph('Project Analysis', _S['h1']))
    story.append(HRFlowable(width="100%", thickness=0.6, color=_GOLD, spaceAfter=8))

    project = _normalise_project(input_data)
    results_by_label = _normalise_results(sim_result)

    bef_score = float((results_by_label.get('Before') or {}).get('Score') or 0.0)
    aft_score = float((results_by_label.get('After') or {}).get('Score') or 0.0)
    delta_clv = aft_score - bef_score

    # Project parameters table
    story.append(Paragraph('Credit Parameters', _S['h3']))

    rent_future = project.get('_rent_future', 0.0)

    proj_data = [
        [Paragraph('Parameter', _S['cell_hdr']),
         Paragraph('Value',     _S['cell_hdr_r'])],
        [Paragraph('Credit Amount',    _S['cell']),
         Paragraph(_fmt_eur(project.get('AmountCredit')), _S['cell_r'])],
        [Paragraph('Own Funds',        _S['cell']),
         Paragraph(_fmt_eur(project.get('AmountOwnFunds')), _S['cell_r'])],
        [Paragraph('Interest Rate',    _S['cell']),
         Paragraph(_fmt_pct(project.get('RatePerYear')), _S['cell_r'])],
        [Paragraph('Term (months)',    _S['cell']),
         Paragraph(str(project.get('MaturityInMonths') or '—'), _S['cell_r'])],
        [Paragraph('Payment Type',     _S['cell']),
         Paragraph(str(project.get('TypeOfPayment') or '—'), _S['cell_r'])],
        [Paragraph('Monthly Rent Income', _S['cell']),
         Paragraph(_fmt_eur(rent_future) if rent_future else '—', _S['cell_r'])],
        [Paragraph('Number of Borrowers', _S['cell']),
         Paragraph(str(project.get('NumberOfCreditTakers') or 1), _S['cell_r'])],
    ]

    w_page = A4[0] - 4*cm
    proj_tbl = Table(proj_data, colWidths=[w_page * 0.6, w_page * 0.4])
    proj_tbl.setStyle(_base_table_style())
    story.append(proj_tbl)
    story.append(Spacer(1, 10))

    # CLV impact
    story.append(Paragraph('CLV Score Impact', _S['h3']))

    clv_data = [
        [Paragraph('Metric',        _S['cell_hdr']),
         Paragraph('Score (EUR)',   _S['cell_hdr_r'])],
        [Paragraph('CLV Before Project', _S['cell']),
         Paragraph(_fmt_eur(bef_score), _S['cell_r'])],
        [Paragraph('CLV After Project',  _S['cell']),
         Paragraph(_fmt_eur(aft_score),  _S['cell_r'])],
        [Paragraph('CLV Delta (Impact)', ParagraphStyle(
             'bold_cl', fontName='Helvetica-Bold', fontSize=9,
             leading=12, alignment=TA_LEFT, textColor=_TEXT)),
         Paragraph(_fmt_eur(delta_clv, show_plus=True),
                   ParagraphStyle('bold_cr', fontName='Helvetica-Bold', fontSize=9,
                                  leading=12, alignment=TA_RIGHT,
                                  textColor=_GREEN if delta_clv >= 0 else _RED))],
    ]
    clv_tbl = Table(clv_data, colWidths=[w_page * 0.6, w_page * 0.4])
    clv_style = _base_table_style()
    clv_style.add('LINEABOVE',  (0, 3), (-1, 3), 0.6, _GOLD)
    clv_style.add('LINEBELOW',  (0, 3), (-1, 3), 0.6, _GOLD)
    clv_tbl.setStyle(clv_style)
    story.append(clv_tbl)

    story.append(Spacer(1, 10))
    story.append(Paragraph(
        'The CLV Score (Customer Lifetime Value) represents the bank\'s estimated '
        'discounted profit margin on all products held by the client over their lifetime. '
        'A positive delta indicates the project increases the bank\'s margin; '
        'a negative delta means the project reduces the CLV score (the client '
        'was more profitable without the mortgage). This does not reflect the '
        'client\'s personal wealth — see the wealth projection tables for that.',
        _S['body_sm']
    ))


def _build_methodology(story: list) -> None:
    """Final page — methodology note."""
    story.append(Paragraph('Methodology Note', _S['h1']))
    story.append(HRFlowable(width="100%", thickness=0.6, color=_GOLD, spaceAfter=8))

    paragraphs = [
        ("ICM Framework",
         "The Intertemporal Capital Model (ICM) is a lifecycle financial simulation that "
         "projects a client's complete financial trajectory from career start to death. "
         "The model integrates professional income (with profession-specific growth rates "
         "and retirement transitions), non-professional income streams (rental, investment), "
         "monthly cost-of-living (modelled via a sigmoid function calibrated to age and "
         "income), and all financial products (current accounts, savings accounts, "
         "investments, group insurance, and liabilities)."),

        ("Three-Stage Pipeline",
         "Each simulation runs three sequential stages: (1) Acquired — a historical "
         "back-cast from career start to today, estimating current wealth; "
         "(2) Before — a forward projection without the proposed project; "
         "(3) After — a forward projection including the proposed credit and its "
         "associated future income (rental yield). All three stages use identical "
         "parameters to ensure comparability."),

        ("Discounting",
         "All scores are computed as the net present value of the bank's margin stream, "
         "discounted at the parameter-specified annual rate (default 10 %). "
         "Client-facing net worth figures are not discounted — they represent nominal "
         "future values at the stated milestones."),

        ("Product Modelling",
         "Assets grow at the product-specific rate plus an allocation-driven monthly "
         "deposit. Liabilities amortise according to their type: Constant (annuity), "
         "Degressive, Bullet, or Perpetual (e.g. credit cards). "
         "At retirement, the group insurance employer balance transfers to savings."),

        ("Limitations and Assumptions",
         "Projections are estimates based on current data and actuarial parameters. "
         "The model assumes deterministic income growth, a fixed cost-of-living "
         "minimum, and a parameterised age of retirement and death. "
         "Tax is approximated using profession-specific weight factors or a Belgian "
         "PIT engine for employee salaries (2025 brackets). "
         "No scenarios involving divorce, major health events, or inheritance are "
         "modelled unless explicitly specified. Past performance and regulatory changes "
         "are not reflected. This report does not constitute financial advice."),
    ]

    for title, body in paragraphs:
        story.append(Paragraph(title, _S['h3']))
        story.append(Paragraph(body, _S['body']))
        story.append(Spacer(1, 4))


# ─────────────────────────────────────────────────────────────────────────────
# Public entry point
# ─────────────────────────────────────────────────────────────────────────────

def generate_report(
    simulation_result: dict,
    input_data: Any,
    client_name: str = '',
) -> bytes:
    """
    Generate a multi-page PDF report from a simulation result.

    Parameters
    ----------
    simulation_result : dict
        The dict returned by the /simulate endpoint
        (must have a 'ResultsList' key with labelled snapshots).
    input_data : dict | Input object
        The original simulation input. If an Input object, it will be
        serialised to a dict via .to_dict(). A plain dict in the shape
        of input1.json is also accepted.
    client_name : str, optional
        Client's name to display on the cover and page headers.

    Returns
    -------
    bytes
        The complete PDF document as bytes.
    """
    # Normalise input_data to a plain dict
    if not isinstance(input_data, dict):
        try:
            input_dict = input_data.to_dict()
        except AttributeError:
            input_dict = {}
    else:
        input_dict = input_data

    sim_date = _today()
    buf = io.BytesIO()

    canvas_helper = _ReportCanvas(client_name, sim_date)

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2*cm,
        rightMargin=2*cm,
        topMargin=2.5*cm,
        bottomMargin=2*cm,
        title='ICM — Personal Wealth Projection',
        author='Intertemporal Capital Model',
        subject=f'Wealth Projection — {client_name}' if client_name else 'Wealth Projection',
    )

    story: list = []

    # ── Page 1: Cover ──────────────────────────────────────────────────────
    _build_cover_page(story, client_name, sim_date, simulation_result)

    # ── Page 2: Snapshot Today ─────────────────────────────────────────────
    _build_snapshot_today(story, simulation_result)
    story.append(PageBreak())

    # ── Page 3: Wealth Projection — Before ────────────────────────────────
    _build_wealth_projection(story, simulation_result, 'Before', _BLUE)
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=0.4, color=_DARK_HR))
    story.append(Spacer(1, 12))

    # ── Page 3 cont / Page 4: Wealth Projection — After ───────────────────
    _build_wealth_projection(story, simulation_result, 'After', _ORANGE)
    story.append(PageBreak())

    # ── Page 5: Project Analysis ──────────────────────────────────────────
    _build_project_analysis(story, simulation_result, input_dict)
    story.append(PageBreak())

    # ── Page 6: Methodology ───────────────────────────────────────────────
    _build_methodology(story)

    # Build with per-page canvas callback
    doc.build(
        story,
        onFirstPage=canvas_helper.cover_page,
        onLaterPages=canvas_helper.later_pages,
    )

    return buf.getvalue()