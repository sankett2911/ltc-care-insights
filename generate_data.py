import pandas as pd
import numpy as np
import os

np.random.seed(42)

STATES = {
    'NC': 180, 'TX': 420, 'FL': 380, 'CA': 450, 'NY': 390,
    'PA': 290, 'OH': 260, 'IL': 240, 'GA': 190, 'VA': 170,
    'MA': 160, 'AZ': 150, 'WA': 140, 'CO': 120, 'TN': 160,
    'IN': 140, 'MO': 150, 'MD': 130, 'WI': 130, 'MN': 120,
}

OWNERSHIP = ['For profit - Corporation', 'Non profit - Corporation', 'Government - State/County', 'For profit - Individual']
PROVIDER_TYPES = ['Medicare and Medicaid', 'Medicare', 'Medicaid']

def generate_facilities():
    rows = []
    fac_id = 1000
    for state, count in STATES.items():
        for _ in range(count):
            fac_id += 1
            overall = np.random.choice([1,2,3,4,5], p=[0.08,0.15,0.30,0.28,0.19])
            health_score = max(1, min(5, overall + np.random.randint(-1, 2)))
            staffing_score = max(1, min(5, overall + np.random.randint(-1, 2)))
            quality_score = max(1, min(5, overall + np.random.randint(-1, 2)))

            rn_hours = round(np.random.normal(0.55, 0.18), 2)
            total_nurse_hours = round(rn_hours + np.random.normal(2.1, 0.4), 2)
            rn_hours = max(0.1, rn_hours)
            total_nurse_hours = max(rn_hours + 0.5, total_nurse_hours)

            beds = np.random.choice([40,60,80,100,120,150,180,200,250], p=[0.05,0.1,0.15,0.2,0.2,0.15,0.08,0.05,0.02])
            occupancy = round(np.random.uniform(0.55, 0.98), 2)
            residents = int(beds * occupancy)

            deficiencies = max(0, int(np.random.exponential(6) * (6 - overall) / 3))
            penalties = max(0, int(np.random.exponential(0.4) * (6 - overall) / 3))
            penalty_amount = penalties * np.random.randint(2000, 25000) if penalties > 0 else 0

            rows.append({
                'PROVNUM': str(fac_id),
                'PROVNAME': f'Care Center {fac_id}',
                'STATE': state,
                'OWNERSHIP': np.random.choice(OWNERSHIP, p=[0.62, 0.26, 0.08, 0.04]),
                'BEDCERT': beds,
                'RESTOT': residents,
                'OVERALL_RATING': overall,
                'HEALTH_INSPECTION_RATING': health_score,
                'STAFFING_RATING': staffing_score,
                'QUALITY_RATING': quality_score,
                'RN_STAFFING_RATING': staffing_score,
                'ADJUSTED_TOTAL_NURSE_STAFFING_HOURS_PER_RESIDENT_PER_DAY': total_nurse_hours,
                'ADJUSTED_RN_STAFFING_HOURS_PER_RESIDENT_PER_DAY': rn_hours,
                'TOTAL_WEIGHTED_HEALTH_SURVEY_SCORE': round(np.random.normal(40, 20) * (6 - health_score) / 3, 1),
                'NUMBER_OF_FACILITY_REPORTED_INCIDENTS': max(0, int(np.random.exponential(1.5))),
                'NUMBER_OF_SUBSTANTIATED_COMPLAINTS': max(0, int(np.random.exponential(0.8))),
                'TOTAL_AMOUNT_OF_FINES_IN_DOLLARS': penalty_amount,
                'TOTAL_PENALTIES': penalties,
                'NUMBER_OF_DEFICIENCIES': deficiencies,
                'PROVIDER_TYPE': np.random.choice(PROVIDER_TYPES, p=[0.75, 0.15, 0.10]),
                'IN_HOSPITAL': np.random.choice([0, 1], p=[0.92, 0.08]),
                'CONTINUING_CARE_RETIREMENT_COMMUNITY': np.random.choice([0, 1], p=[0.85, 0.15]),
                'LEGAL_BUSINESS_NAME': f'Healthcare Group {np.random.randint(1, 80)}',
                'CITY': f'City_{np.random.randint(1,50)}',
                'ZIP': f'{np.random.randint(10000, 99999)}',
            })
    return pd.DataFrame(rows)


def generate_quality_measures(facilities_df):
    measures = [
        ('Long-Stay: % residents with pressure ulcers', 'Long-Stay', 3.2, 1.5, False),
        ('Long-Stay: % residents given influenza vaccine', 'Long-Stay', 89.0, 8.0, True),
        ('Long-Stay: % residents with urinary tract infection', 'Long-Stay', 2.8, 1.4, False),
        ('Long-Stay: % residents who fell and were injured', 'Long-Stay', 3.1, 1.6, False),
        ('Long-Stay: % residents with antipsychotic medication', 'Long-Stay', 14.5, 4.5, False),
        ('Long-Stay: % residents losing too much weight', 'Long-Stay', 4.2, 2.1, False),
        ('Long-Stay: % residents depressive symptoms', 'Long-Stay', 5.8, 2.8, False),
        ('Short-Stay: % residents re-hospitalized', 'Short-Stay', 15.2, 4.5, False),
        ('Short-Stay: % residents with pressure ulcers', 'Short-Stay', 1.1, 0.7, False),
        ('Short-Stay: % residents given influenza vaccine', 'Short-Stay', 88.0, 9.0, True),
        ('Short-Stay: % residents with improved mobility', 'Short-Stay', 68.0, 9.0, True),
        ('Short-Stay: % residents who newly received antipsychotic', 'Short-Stay', 1.8, 1.0, False),
    ]
    rows = []
    for _, fac in facilities_df.iterrows():
        quality_multiplier = (6 - fac['QUALITY_RATING']) / 3
        for measure_name, stay_type, base, std, higher_is_better in measures:
            if higher_is_better:
                value = round(min(100, max(0, np.random.normal(
                    base - (quality_multiplier - 1) * std * 2, std))), 1)
            else:
                value = round(max(0, np.random.normal(
                    base * quality_multiplier, std)), 1)
            rows.append({
                'PROVNUM': fac['PROVNUM'],
                'MEASURE_CODE': measure_name.split(':')[0][:20].strip().replace(' ', '_').upper()[:15] + f'_{len(rows)%12}',
                'MEASURE_DESCRIPTION': measure_name,
                'STAY_TYPE': stay_type,
                'SCORE': value,
                'HIGHER_IS_BETTER': higher_is_better,
                'FOOTNOTE': '',
            })
    return pd.DataFrame(rows)


if __name__ == '__main__':
    print("Generating facilities...")
    fac_df = generate_facilities()
    print(f"  {len(fac_df)} facilities across {fac_df['STATE'].nunique()} states")

    print("Generating quality measures...")
    qm_df = generate_quality_measures(fac_df)
    print(f"  {len(qm_df)} quality measure records")

    os.makedirs('data', exist_ok=True)
    fac_df.to_csv('data/nh_providers.csv', index=False)
    qm_df.to_csv('data/nh_quality_measures.csv', index=False)
    print("Saved to data/")
