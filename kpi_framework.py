# kpi_framework.py
# This file defines our KPI framework from first principles
# In plain English: we decide WHAT to measure and WHY
# before we touch a single number
# This is exactly what a senior analyst does on day one
# of joining an organisation with no existing data function

# A KPI is a dictionary (think of it like a form with fields)
# Each KPI has:
# - name        : what we call it
# - description : what it measures in plain English
# - category    : which part of the organisation it relates to
# - unit        : what the number means (%, number, ratio)
# - target      : what good looks like
# - warning     : where we start getting concerned
# - critical    : where it becomes a serious problem
# - higher_is   : True if higher number = better, False if higher = worse
# - why_it_matters: plain English explanation for non-technical leaders

KPI_FRAMEWORK = [

    # ── WORKFORCE KPIs ────────────────────────────────────────────
    {
        'name'          : 'Vacancy Rate',
        'description'   : 'Percentage of posts that are currently unfilled',
        'category'      : 'Workforce',
        'unit'          : '%',
        'target'        : 5.0,
        'warning'       : 8.0,
        'critical'      : 12.0,
        'higher_is_good': False,
        'why_it_matters': (
            'High vacancy rates mean existing staff are stretched thin, '
            'increasing burnout risk and reducing care quality. '
            'Above 12% is considered a workforce crisis threshold.'
        )
    },
    {
        'name'          : 'Staff to Patient Ratio',
        'description'   : 'Number of clinical staff per 100 patients',
        'category'      : 'Workforce',
        'unit'          : 'ratio',
        'target'        : 8.0,
        'warning'       : 6.0,
        'critical'      : 4.0,
        'higher_is_good': True,
        'why_it_matters': (
            'Lower ratios mean each staff member is responsible for more '
            'patients. Below 4 staff per 100 patients significantly '
            'increases risk of adverse events.'
        )
    },
    {
        'name'          : 'Nursing Vacancy Rate',
        'description'   : 'Percentage of nursing posts that are unfilled',
        'category'      : 'Workforce',
        'unit'          : '%',
        'target'        : 5.0,
        'warning'       : 10.0,
        'critical'      : 15.0,
        'higher_is_good': False,
        'why_it_matters': (
            'Nursing vacancies are a leading indicator of care quality risk. '
            'NHS England monitors this as a core safety metric.'
        )
    },

    # ── OPERATIONAL KPIs ──────────────────────────────────────────
    {
        'name'          : 'A&E 4 Hour Target',
        'description'   : 'Percentage of A&E patients seen within 4 hours',
        'category'      : 'Operational',
        'unit'          : '%',
        'target'        : 95.0,
        'warning'       : 85.0,
        'critical'      : 75.0,
        'higher_is_good': True,
        'why_it_matters': (
            'The NHS constitutional standard requires 95% of patients '
            'to be seen within 4 hours. Performance below 75% indicates '
            'serious operational pressure and patient safety risk.'
        )
    },
    {
        'name'          : 'Bed Occupancy Rate',
        'description'   : 'Percentage of available beds that are occupied',
        'category'      : 'Operational',
        'unit'          : '%',
        'target'        : 85.0,
        'warning'       : 92.0,
        'critical'      : 95.0,
        'higher_is_good': False,
        'why_it_matters': (
            'NHS England considers above 85% occupancy as the point '
            'where infection risk and patient flow problems begin. '
            'Above 95% is considered a capacity crisis.'
        )
    },
    {
        'name'          : 'Average Length of Stay',
        'description'   : 'Average number of days a patient stays in hospital',
        'category'      : 'Operational',
        'unit'          : 'days',
        'target'        : 4.5,
        'warning'       : 6.0,
        'critical'      : 8.0,
        'higher_is_good': False,
        'why_it_matters': (
            'Longer stays indicate delayed discharges, flow problems, '
            'or patient complexity issues. Each extra day costs the NHS '
            'approximately £400 and occupies a bed needed by others.'
        )
    },

    # ── STRATEGIC KPIs ────────────────────────────────────────────
    {
        'name'          : 'Sickness Absence Rate',
        'description'   : 'Percentage of working days lost to staff sickness',
        'category'      : 'Strategic',
        'unit'          : '%',
        'target'        : 3.5,
        'warning'       : 5.0,
        'critical'      : 7.0,
        'higher_is_good': False,
        'why_it_matters': (
            'High sickness absence is both a cost driver and a signal '
            'of workforce wellbeing problems. The NHS average is around '
            '5.5% — trusts above 7% are considered high risk.'
        )
    },
    {
        'name'          : 'Bank and Agency Staff Rate',
        'description'   : 'Percentage of shifts filled by temporary staff',
        'category'      : 'Strategic',
        'unit'          : '%',
        'target'        : 8.0,
        'warning'       : 15.0,
        'critical'      : 25.0,
        'higher_is_good': False,
        'why_it_matters': (
            'High reliance on agency staff is significantly more expensive '
            'than permanent staff and is associated with lower care '
            'continuity and quality. Above 25% is financially unsustainable.'
        )
    }
]

# ── HELPER FUNCTIONS ──────────────────────────────────────────────

def get_kpi_status(kpi_name, value):
    """
    Given a KPI name and a value, returns whether it is
    GREEN (on target), AMBER (warning), or RED (critical)
    Like a traffic light system for performance
    """
    # Find the KPI definition
    kpi = next((k for k in KPI_FRAMEWORK if k['name'] == kpi_name), None)
    if not kpi:
        return 'UNKNOWN'

    if kpi['higher_is_good']:
        # Higher is better (e.g. A&E target — we WANT high %)
        if value >= kpi['target']:
            return 'GREEN'
        elif value >= kpi['warning']:
            return 'AMBER'
        else:
            return 'RED'
    else:
        # Lower is better (e.g. vacancy rate — we WANT low %)
        if value <= kpi['target']:
            return 'GREEN'
        elif value <= kpi['warning']:
            return 'AMBER'
        else:
            return 'RED'

def get_kpi_by_category(category):
    """Returns all KPIs for a given category"""
    return [k for k in KPI_FRAMEWORK if k['category'] == category]

def print_framework_summary():
    """Prints a readable summary of our KPI framework"""
    print("\n" + "="*65)
    print("  NHS ORGANISATIONAL KPI FRAMEWORK")
    print("  Defined from first principles — no existing framework used")
    print("="*65)

    categories = ['Workforce', 'Operational', 'Strategic']

    for category in categories:
        kpis = get_kpi_by_category(category)
        print(f"\n── {category.upper()} KPIs ({'─'*(50-len(category))})")

        for kpi in kpis:
            direction = "↑ Higher is better" if kpi['higher_is_good'] \
                        else "↓ Lower is better"
            print(f"\n  {kpi['name']} ({kpi['unit']})")
            print(f"  {direction}")
            print(f"  Target: {kpi['target']} | "
                  f"Warning: {kpi['warning']} | "
                  f"Critical: {kpi['critical']}")
            print(f"  Why it matters: {kpi['why_it_matters'][:80]}...")

    print(f"\n{'='*65}")
    print(f"  Total KPIs defined: {len(KPI_FRAMEWORK)}")
    print(f"  Categories: {len(categories)}")
    print(f"{'='*65}\n")

if __name__ == '__main__':
    print_framework_summary()

    # Test the traffic light system
    print("── TRAFFIC LIGHT TEST ──────────────────────────────────")
    print(f"Vacancy Rate at 4%  → {get_kpi_status('Vacancy Rate', 4)}")
    print(f"Vacancy Rate at 9%  → {get_kpi_status('Vacancy Rate', 9)}")
    print(f"Vacancy Rate at 14% → {get_kpi_status('Vacancy Rate', 14)}")
    print(f"A&E Target at 96%   → {get_kpi_status('A&E 4 Hour Target', 96)}")
    print(f"A&E Target at 80%   → {get_kpi_status('A&E 4 Hour Target', 80)}")