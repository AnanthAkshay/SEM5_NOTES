#!/usr/bin/env python3
"""
SEM 5 · ISE Notes Portal - Official Course Registry & Metadata Synchronizer
Single Source of Truth: data/subjects.js

Enforces Strict Policy:
Every unit shows ONLY (in this exact order):
  1. Interactive HTML Notes (Unit N: Interactive Notes)
  2. Handwritten Notebook (PDF)
  3. Recent Notes (from subject's recent-notes/ folder, mapped to appropriate unit)

All older faculty slides, alternate/condensed notes, and past archives are
moved to archive/removed-from-site/ and never registered or served.
"""

import os
import re
import json
import hashlib
import subprocess

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

# Authoritative Recent Notes Mapping per Subject
RECENT_NOTES_REGISTRY = {
    'ml': {
        'ml-unit1-complete.pdf': {
            'unit': 1,
            'title': "Unit 1 - Complete Notes (Chapters 2–3: Understanding Data & Learning Theory)",
            'tag': "Recent Notes"
        },
        'ml-unit3-complete.pdf': {
            'unit': 3,
            'title': "Unit 3 - Complete Notes (Chapters 4–6: Similarity, Regression & Decision Trees)",
            'tag': "Recent Notes"
        },
        'ml-unit4-complete.pdf': {
            'unit': 4,
            'title': "Unit 4 - Complete Notes (Chapters 7, 8 & 10: FOIL, Naive Bayes & ANN)",
            'tag': "Recent Notes"
        },
        'ml-unit5-complete.pdf': {
            'unit': 5,
            'title': "Unit 5 - Complete Notes (Chapters 12–13: Ensemble Learning & Clustering)",
            'tag': "Recent Notes"
        }
    },
    'se': {
        'unit-1-1.pdf': {
            'unit': 1,
            'title': "Unit 1 - Part 1: Professional Software Development & Ethics",
            'tag': "Recent Notes"
        },
        'unit-1-2.pdf': {
            'unit': 1,
            'title': "Unit 1 - Part 2: Software Process Models",
            'tag': "Recent Notes"
        },
        'unit-1-3.pdf': {
            'unit': 1,
            'title': "Unit 1 - Part 3: Agile Software Development & Scrum",
            'tag': "Recent Notes"
        },
        'unit-2-2.pdf': {
            'unit': 2,
            'title': "Unit 2 - Part 2: Requirements Specification & Modeling",
            'tag': "Recent Notes"
        },
        'unit-2-system-modeling.pdf': {
            'unit': 2,
            'title': "Unit 2 - System Modeling (Context, Interaction, Structural, Behavioral)",
            'tag': "Recent Notes"
        },
        'unit-3-2.pdf': {
            'unit': 3,
            'title': "Unit 3 - Chapter 6: Architectural Design",
            'tag': "Recent Notes"
        },
        'unit-3-1.pdf': {
            'unit': 3,
            'title': "Unit 3 - Chapter 7: Design and Implementation",
            'tag': "Recent Notes"
        },
        'unit-4-1.pdf': {
            'unit': 4,
            'title': "Unit 4 - Chapter 8: Software Testing",
            'tag': "Recent Notes"
        },
        'unit-4-2.pdf': {
            'unit': 4,
            'title': "Unit 4 - Chapter 9: Software Evolution",
            'tag': "Recent Notes"
        },
        'unit-5-1.pdf': {
            'unit': 5,
            'title': "Unit 5 - Chapter 22: Project Management",
            'tag': "Recent Notes"
        },
        'unit-5-2.pdf': {
            'unit': 5,
            'title': "Unit 5 - Chapter 23: Project Planning",
            'tag': "Recent Notes"
        }
    },
    'cn': {
        'cn-unit1-complete.pdf': {
            'unit': 1,
            'title': "Unit 1 - Complete Lecture Deck: Physical & Data Link Layer",
            'tag': "Recent Notes"
        },
        'cn-unit2-complete.pdf': {
            'unit': 2,
            'title': "Unit 2 - Complete Lecture Deck: Network Layer & Routing Protocols",
            'tag': "Recent Notes"
        },
        'cn-unit3a-ipv4.pdf': {
            'unit': 3,
            'title': "Unit 3A - IPv4 Addressing & Subnetting (CIDR & VLSM)",
            'tag': "Recent Notes"
        }
    },
    'toc': {
        'toc-notes-complete.pdf': {
            'unit': 'Units 1–5',
            'title': "Theory of Computation Complete Course Notebook",
            'tag': "Recent Notes",
            'coverageTag': "Covers Units 1–5"
        },
        'toc-notes-oken.pdf': {
            'unit': 'Units 1–5',
            'title': "Theory of Computation Handwritten Class Notebook (Part 2)",
            'tag': "Recent Notes",
            'coverageTag': "Covers Units 1–5"
        }
    },
    'ai': {
        'ai-unit-1.pdf': {
            'unit': 1,
            'title': "Unit 1 Notes",
            'tag': "Recent Notes"
        },
        'ai-unit-2.pdf': {
            'unit': 2,
            'title': "Unit 2 Notes",
            'tag': "Recent Notes"
        },
        'ai-unit-3.pdf': {
            'unit': 3,
            'title': "Unit 3 - Knowledge Representation & Reasoning (Propositional, Wumpus, FOL & Chaining)",
            'tag': "Recent Notes"
        },
        'ai-unit-4.pdf': {
            'unit': 4,
            'title': "Unit 4 - Uncertainty, Bayesian Networks & Generative AI (LLMs & Transformers)",
            'tag': "Recent Notes"
        },
        'ai-unit-5.pdf': {
            'unit': 5,
            'title': "Unit 5 (Part 1) - Prompt Engineering, Evaluation & Hallucinations",
            'tag': "Recent Notes"
        },
        'ai-unit-5-part2.pdf': {
            'unit': 5,
            'title': "Unit 5 (Part 2) - Responsible & Ethical AI and Industry Applications",
            'tag': "Recent Notes"
        }
    },
    'rmipr': {
        'rm-ipr-unit1.pdf': {
            'unit': 1,
            'title': "Unit 1 - Research Methodology Presentation Deck",
            'tag': "Recent Notes"
        },
        'rm-ipr-unit2.pdf': {
            'unit': 2,
            'title': "Unit 2 - Research Design & Sampling Presentation Deck",
            'tag': "Recent Notes"
        },
        'rm-ipr-unit3-part1.pdf': {
            'unit': 3,
            'title': "Unit 3 - Intellectual Property Rights & Patents (Part 1)",
            'tag': "Recent Notes"
        },
        'rm-ipr-unit3-numericals.pdf': {
            'unit': 3,
            'title': "Unit 3 - Hypothesis Testing Numerical Problems (Z, t, Chi-Square)",
            'tag': "Recent Notes"
        },
        'rm-ipr-unit4.pdf': {
            'unit': 4,
            'title': "Unit 4 - IPR Forms, TRIPS, PCT & Patent Filing Procedures",
            'tag': "Recent Notes"
        },
        'rm-ipr-unit5.pdf': {
            'unit': 5,
            'title': "Unit 5 - Industrial Designs, Trademarks, Copyrights & Remedies",
            'tag': "Recent Notes"
        }
    },
    'reactjs': {
        'reactjs-unit1.pdf': {
            'unit': 1,
            'title': "Unit 1 - Foundations of React, Virtual DOM & JSX",
            'tag': "Recent Notes"
        },
        'reactjs-unit2.pdf': {
            'unit': 2,
            'title': "Unit 2 - Components, State Management & Hooks",
            'tag': "Recent Notes"
        },
        'reactjs-unit3.pdf': {
            'unit': 3,
            'title': "Unit 3 - Event Handling, SyntheticEvent & Controlled Forms",
            'tag': "Recent Notes"
        },
        'reactjs-unit4.pdf': {
            'unit': 4,
            'title': "Unit 4 - React DevTools, Profiler & React Router",
            'tag': "Recent Notes"
        },
        'reactjs-unit5.pdf': {
            'unit': 5,
            'title': "Unit 5 - Styling, Hooks, .env & Netlify Deployment",
            'tag': "Recent Notes"
        }
    },
    'evs': {
        'evs-unit-1.pdf': {
            'unit': 1,
            'title': "Unit 1 - Ecosystems & Biodiversity Presentation Deck",
            'tag': "Recent Notes"
        },
        'evs-unit-2.pdf': {
            'unit': 2,
            'title': "Unit 2 - Natural Resources & Conservation Presentation Deck",
            'tag': "Recent Notes"
        }
    }
}

def clean_practice_title(filename):
    base, ext = os.path.splitext(filename)
    low = base.lower()

    if 'see' in low or 'makeup' in low or 'make-up' in low:
        year = re.search(r'20\d\d', low)
        yr_str = year.group(0) if year else ''
        term = ''
        if 'jan' in low: term = ' (Jan)'
        elif 'feb' in low: term = ' (Feb)'
        elif 'apr' in low: term = ' (Apr)'
        elif 'may' in low: term = ' (May)'
        elif 'july' in low: term = ' (July)'

        kind = 'SEE'
        if 'makeup' in low or 'make-up' in low:
            kind = 'SEE Make-Up'
        elif 'supply' in low or 'supplementary' in low or 'supple' in low:
            kind = 'SEE Supplementary'
        elif 'backlog' in low:
            kind = 'SEE Backlog'

        suffix = ''
        if low.endswith('-o') or '2025-o' in low:
            suffix = ' (Alternate Scheme)'
        elif 'old' in low:
            suffix = ' (Old Scheme)'

        return f"{kind} Question Paper {yr_str}{term}{suffix}".strip()

    if 'cie' in low:
        year = re.search(r'20\d\d', low)
        yr_str = f" ({year.group(0)})" if year else ''
        if 'sample-cie-question-board' in low:
            return "Sample CIE Question Board Reference"
        if 'cie1-and-2' in low or 'cie1-2' in low or 'cie-1-and-2' in low:
            return f"CIE-1 & CIE-2 Question Papers{yr_str}"
        if 'cie1' in low or 'cie-1' in low:
            return f"CIE-1 Question Paper{yr_str}"
        if 'cie2' in low or 'cie-2' in low:
            return f"CIE-2 Question Paper{yr_str}"
        return f"CIE Question Paper{yr_str}"

    custom_practice = {
        'rmipr-assignment-1': "Assignment 1 (Research Problem Formulation)",
        'rmipr-assignment-2': "Assignment 2 (Research Design & Methods)",
        'rmipr-important-questions': "RM & IPR Important Questions & Model Answers",
        'rmipr-quiz': "RM & IPR Objective Practice Quiz",
        'rmipr-unit1-worksheet': "Unit 1 Revision Worksheet",
        'rmipr-unit2-worksheet': "Unit 2 Revision Worksheet",
        'rmipr-unit3-worksheet': "Unit 3 Revision Worksheet",
        'unit-1-qb': "Unit 1 Question Bank & Exercises",
    }
    for k, v in custom_practice.items():
        if k in low:
            return v

    cleaned = re.sub(r'^(ml|se|cn|is53-cn|toc|ai|rmipr|rm-ipr|reactjs|evs)-', '', base)
    cleaned = cleaned.replace('-', ' ').replace('_', ' ')
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned.title()

def sync_subjects():
    print("=" * 70)
    print("SYNCING data/subjects.js (ONLY: HTML Notes + Handwritten + Recent Notes)")
    print("=" * 70)

    # 1. Load scope.json
    scope_file = os.path.join(REPO_ROOT, 'data', 'scope.json')
    with open(scope_file, 'r', encoding='utf-8') as f:
        scope_data = json.load(f)

    # 2. Baseline course schemas & scheme metadata from existing subjects.js / git pre-sync-folders
    existing_subjects_map = {}
    existing_scheme = None
    subjects_js_path = os.path.join(REPO_ROOT, 'data', 'subjects.js')
    for source_label, loader in [
        ('current data/subjects.js', lambda: open(subjects_js_path, 'r', encoding='utf-8').read() if os.path.exists(subjects_js_path) else ''),
        ('git pre-sync-folders:data/subjects.js', lambda: subprocess.check_output(['git', 'show', 'pre-sync-folders:data/subjects.js'], cwd=REPO_ROOT).decode('utf-8')),
    ]:
        try:
            raw_base = loader()
            m_base = re.search(r'window\.SEM5_DATA\s*=\s*(\{[\s\S]*?\n\});', raw_base)
            if m_base:
                parsed_base = json.loads(m_base.group(1))
                if not existing_subjects_map:
                    for s in parsed_base.get('subjects', []):
                        existing_subjects_map[s['id']] = s
                if existing_scheme is None and 'scheme' in parsed_base:
                    existing_scheme = parsed_base['scheme']
        except Exception as e:
            print(f"Notice: {source_label} load: {e}")

    notes_dir = os.path.join(REPO_ROOT, 'notes')
    subjects_order = ['ml', 'se', 'cn', 'toc', 'ai', 'ml-lab', 'cn-lab', 'rmipr', 'reactjs', 'evs']

    ML_LAB_SPEC = {
        'code': 'ISL56',
        'title': 'Machine Learning Lab -1',
        'credits': '0:0:1',
        'contactHours': '15P (2 hrs/week)',
        'coordinator': 'Dr. Shruti G',
        'prerequisites': 'Python',
        'description': 'Hands-on data visualization dashboards using Tableau (Part A) and machine learning algorithm implementations in Python on standard UCI benchmark datasets (Part B).',
        'partATitle': 'Tableau Interactive Visual Analytics Dashboards',
        'partBTitle': 'Python Machine Learning Programs (1–9)',
        'partA': [
            {
                'slNo': 1,
                'title': 'Exploring and Visualizing Sales Data in Tableau',
                'tasks': [
                    'Import a sample sales dataset into Tableau.',
                    'Create a bar chart showing total sales by product category.',
                    'Create a line chart showing monthly sales trends over the past year.',
                    'Create a geographic map showing sales distribution by region.',
                    'Use a dual-axis chart or side-by-side bar charts to compare sales and return rates across regions.'
                ],
                'localDatasets': [
                    {'label': 'tableau-sales-dataset.xlsx', 'path': 'notes/ml-lab/datasets/tableau-sales-dataset.xlsx'}
                ],
                'resources': [
                    {'label': 'Exp 1 Guide (PDF)', 'path': 'notes/ml-lab/part-a/part-a-prog1-sales-visualization.pdf', 'kind': 'pdf', 'download': 'notes/ml-lab/part-a/part-a-prog1-sales-visualization.pdf', 'downloadExt': 'PDF'}
                ]
            },
            {
                'slNo': 2,
                'title': 'Customer Purchase Behavior & Advanced Visualizations',
                'tasks': [
                    'Create a scatter plot showing relationship between customer age and total spending.',
                    'Create a heat map illustrating product sales intensity by store location.',
                    'Create a dual-axis chart comparing sales and profit margins over time.',
                    'Create a bar chart or treemap showing total sales revenue by product and region.'
                ],
                'localDatasets': [
                    {'label': 'customer-purchases.xlsx', 'path': 'notes/ml-lab/datasets/customer-purchases.xlsx'}
                ],
                'resources': [
                    {'label': 'Exp 2 Guide (PDF)', 'path': 'notes/ml-lab/part-a/part-a-prog2-customer-purchases.pdf', 'kind': 'pdf', 'download': 'notes/ml-lab/part-a/part-a-prog2-customer-purchases.pdf', 'downloadExt': 'PDF'}
                ]
            },
            {
                'slNo': 3,
                'title': 'Analyzing Sales Performance Dashboard',
                'tasks': [
                    'Create a line chart to show sales trends over time.',
                    'Create a bar chart to compare sales across different regions.',
                    'Use a pie chart to display the distribution of sales among different product categories.',
                    'Create a dashboard combining these visualizations to provide an overall view of sales performance.'
                ],
                'localDatasets': [
                    {'label': 'tableau-sales-dataset.xlsx', 'path': 'notes/ml-lab/datasets/tableau-sales-dataset.xlsx'}
                ],
                'resources': [
                    {'label': 'Exp 3 Guide (PDF)', 'path': 'notes/ml-lab/part-a/part-a-prog3-sales-performance.pdf', 'kind': 'pdf', 'download': 'notes/ml-lab/part-a/part-a-prog3-sales-performance.pdf', 'downloadExt': 'PDF'}
                ]
            }
        ],
        'partB': [
            {
                'slNo': 1,
                'title': 'Wine Quality Dataset Regression Analysis',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/wine+quality',
                'tasks': [
                    'Analyze and visualize the dataset to understand relationship between physicochemical features and wine quality.',
                    'Build a regression model using Linear Regression and Ridge Regression.',
                    'Evaluate and interpret model performance using R², RMSE, and MAE metrics.'
                ],
                'localDatasets': [
                    {'label': 'winequality-red.csv', 'path': 'notes/ml-lab/datasets/winequality-red.csv'}
                ],
                'resources': [
                    {'label': 'Program 1 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog1.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog1.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 2,
                'title': 'Heart Disease Dataset Logistic Classification',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/heart+disease',
                'tasks': [
                    'Analyze clinical patterns and relationships among features and heart disease outcomes.',
                    'Build a classification model using Logistic Regression and Multinomial Logistic Regression.',
                    'Evaluate performance using Accuracy, Precision, Recall, F1-score, and ROC-AUC metrics.'
                ],
                'localDatasets': [
                    {'label': 'heart-disease.csv', 'path': 'notes/ml-lab/datasets/heart-disease.csv'}
                ],
                'resources': [
                    {'label': 'Program 2 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog2.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog2.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 3,
                'title': 'Parkinson’s Disease Dataset KNN & Weighted KNN',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/parkinsons',
                'tasks': [
                    'Explore correlations among speech and biomedical features related to Parkinson’s disease.',
                    'Build a classification model using K-Nearest Neighbors (KNN) and Weighted KNN.',
                    'Use the Elbow Method to determine optimal value of k, and evaluate using Accuracy and Confusion Matrix.'
                ],
                'localDatasets': [
                    {'label': 'parkinsons-updrs.csv', 'path': 'notes/ml-lab/datasets/parkinsons-updrs.csv'}
                ],
                'resources': [
                    {'label': 'Program 3 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog3.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog3.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 4,
                'title': 'Breast Cancer Diagnostic Classification using PCA & Kernel SVM',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/breast+cancer+wisconsin+(diagnostic)',
                'tasks': [
                    'Explore feature correlations among diagnostic attributes.',
                    'Apply Principal Component Analysis (PCA) for dimensionality reduction.',
                    'Build a classification model using Support Vector Machine (SVM) with RBF Kernel, evaluating with Accuracy and ROC-AUC.'
                ],
                'localDatasets': [
                    {'label': 'breast-cancer-wisconsin.csv', 'path': 'notes/ml-lab/datasets/breast-cancer-wisconsin.csv'}
                ],
                'resources': [
                    {'label': 'Program 4 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog4.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog4.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 5,
                'title': 'Human Activity Recognition with Random Forest & Extra Trees',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/human+activity+recognition+using+smartphones',
                'tasks': [
                    'Explore feature distributions from smartphone sensor data.',
                    'Build a classification model using Random Forest and Extra Trees Classifier.',
                    'Evaluate model performance using Accuracy and Macro-F1 Score.'
                ],
                'localDatasets': [
                    {'label': 'har-smartphones-dataset.zip', 'path': 'notes/ml-lab/datasets/har-smartphones-dataset.zip'}
                ],
                'resources': [
                    {'label': 'Program 5 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog5.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog5.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 6,
                'title': 'Spambase Dataset Email Filtering with Gaussian Naïve Bayes',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/spambase',
                'tasks': [
                    'Analyze word frequency, character frequency, and capital run length distributions.',
                    'Build a classification model using Naïve Bayes and Gaussian Naïve Bayes.',
                    'Evaluate using Accuracy, Precision, Recall, and F1-score.'
                ],
                'localDatasets': [
                    {'label': 'spambase.csv', 'path': 'notes/ml-lab/datasets/spambase.csv'}
                ],
                'resources': [
                    {'label': 'Program 6 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog6.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog6.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 7,
                'title': 'Credit Card Default Prediction with Data Balancing (SMOTE)',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/default+of+credit+card+clients',
                'tasks': [
                    'Analyze class imbalance between defaulters and non-defaulters.',
                    'Apply data balancing techniques (oversampling, undersampling, and SMOTE).',
                    'Build baseline Random Forest and Gradient Boosting models, comparing Precision, Recall, F1, ROC-AUC, and PR-AUC.'
                ],
                'localDatasets': [
                    {'label': 'credit-card-default.csv', 'path': 'notes/ml-lab/datasets/credit-card-default.csv'}
                ],
                'resources': [
                    {'label': 'Program 7 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog7.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog7.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 8,
                'title': 'Bank Marketing Term Deposit Bayesian Classification',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/bank+marketing',
                'tasks': [
                    'Analyze customer features subscribing to term deposits.',
                    'Develop a Bayesian classification model and compare with Logistic Regression.',
                    'Evaluate using Accuracy and ROC-AUC, justifying the better-performing model.'
                ],
                'localDatasets': [
                    {'label': 'bank-full.csv', 'path': 'notes/ml-lab/datasets/bank-full.csv'}
                ],
                'resources': [
                    {'label': 'Program 8 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog8.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog8.ipynb', 'downloadExt': 'IPYNB'}
                ]
            },
            {
                'slNo': 9,
                'title': 'Optical Handwritten Digits Recognition using Multilayer Perceptron (MLP)',
                'dataset': 'https://archive.ics.uci.edu/ml/datasets/optical+recognition+of+handwritten+digits',
                'tasks': [
                    'Visualize sample digit images and feature patterns.',
                    'Build an MLP neural network model for digit recognition with different hidden layer sizes.',
                    'Evaluate using Accuracy and Confusion Matrix, comparing network architecture effects.'
                ],
                'localDatasets': [
                    {'label': 'optical-digits.csv', 'path': 'notes/ml-lab/datasets/optical-digits.csv'}
                ],
                'resources': [
                    {'label': 'Program 9 Guide & Code', 'path': 'notes/ml-lab/part-b/ml-prog9.html', 'kind': 'html', 'download': 'notes/ml-lab/part-b/ml-prog9.ipynb', 'downloadExt': 'IPYNB'}
                ]
            }
        ],
        'evaluation': {
            'cie': '50 Marks (Internal Test: 20 Marks, Weekly Lab Record: 20 Marks, Quiz: 10 Marks)',
            'see': '50 Marks (Conduction, Calculation, Record: 30 Marks + Procedure/Viva)'
        }
    }

    ML_LAB_SYLLABUS = {
        'units': [
            {
                'title': 'Part A: Interactive Visual Analytics with Tableau (Programs 1–3)',
                'topics': 'Exploring & Visualizing Sales Data (bar, line, geographic map, dual-axis return rates); Customer Purchases behavior (scatter plot, store heatmap, profit margin dual-axis, treemap); Analyzing Sales Performance Dashboard.'
            },
            {
                'title': 'Part B: Supervised, Ensemble & Neural ML in Python (Programs 1–9)',
                'topics': 'Wine Quality (Linear & Ridge Regression); Heart Disease (Binary & Multinomial Logistic Regression); Parkinson’s (KNN & Weighted KNN with Elbow Method); Breast Cancer (PCA + RBF SVM); HAR Smartphones (Random Forest & Extra Trees); Spambase (Naive Bayes & Gaussian NB); Credit Card Default (SMOTE & Gradient Boosting); Bank Marketing (Bayesian vs Logistic Regression); Optical Digits (MLP architectures).'
            }
        ],
        'textbook': {
            'title': 'Machine Learning',
            'authors': 'S. Sridhar & M. Vijayalakshmi',
            'edition': 'First Edition, 2021',
            'publisher': 'Oxford University Press'
        },
        'referenceBooks': [
            {
                'title': 'Machine Learning',
                'authors': 'T. M. Mitchell',
                'edition': '1997 Edition',
                'publisher': 'McGraw Hill'
            },
            {
                'title': 'Machine Learning: Theory and Practice',
                'authors': 'M. N. Murty & Ananthanarayana V. S.',
                'edition': '2024 Edition',
                'publisher': 'Universities Press (India) Pvt. Ltd.'
            },
            {
                'title': 'Machine Learning - An Algorithmic Perspective',
                'authors': 'Stephen Marsland',
                'edition': 'Second Edition, 2015',
                'publisher': 'CRC Press - Taylor and Francis Group'
            }
        ],
        'courseOutcomes': [
            {'co': 'CO1', 'text': 'Understand and implement various machine learning procedures and algorithms using appropriate datasets.', 'mapping': 'PO: 1, 2, 3, 4, 5 | PSO: 1, 3'},
            {'co': 'CO2', 'text': 'Design and develop Java/Python programs for supervised, unsupervised, and ensemble learning methods.', 'mapping': 'PO: 1, 2, 3, 4, 5 | PSO: 1, 3'},
            {'co': 'CO3', 'text': 'Apply machine learning techniques to analyze and solve real-world problems.', 'mapping': 'PO: 1, 2, 3, 4, 5 | PSO: 1, 3'}
        ],
        'evaluationScheme': {
            'details': [
                {'component': 'CIE — Internal Test', 'marks': 20, 'cos': 'CO1, CO2, CO3'},
                {'component': 'CIE — Weekly Evaluation (Lab Record)', 'marks': 20, 'cos': 'CO1, CO2, CO3'},
                {'component': 'CIE — Lab Quiz', 'marks': 10, 'cos': 'CO1, CO2, CO3'},
                {'component': 'SEE — Conduction, Calculation, Record & Viva', 'marks': 50, 'cos': 'CO1, CO2, CO3'}
            ]
        }
    }

    CN_LAB_SPEC = {
        'code': 'ISL57',
        'title': 'Computer Networks Laboratory',
        'credits': '0:0:1',
        'contactHours': '15P (2 hrs/week)',
        'coordinator': 'Charunayana V',
        'prerequisites': 'NIL',
        'description': 'Implementation of layered networking protocols in C, C++, Java & Python (Part A) and simulation of point-to-point, ring & star network topologies using NS-2 (Part B).',
        'partATitle': 'Layered Protocol Implementations (C · C++ · Java · Python)',
        'partBTitle': 'NS-2 Network Topology Simulations (Tcl & AWK)',
        'partA': [
            {
                'slNo': 1,
                'title': 'Internet Checksum Error Detection',
                'description': 'Implement Internet Checksum generation at sender and verification at receiver for both without-error and with-error cases.',
                'resources': [{'label': 'Program 1 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog1.html', 'kind': 'html'}]
            },
            {
                'slNo': 2,
                'title': '16-Bit CRC-CCITT Error Detection',
                'description': 'Implement 16-bit CRC error detection: generate codeword at sender and verify correctness for without-error and with-error cases.',
                'resources': [{'label': 'Program 2 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog2.html', 'kind': 'html'}]
            },
            {
                'slNo': 3,
                'title': 'Distance Vector Routing Algorithm',
                'description': 'Find shortest paths from any source node to all other nodes (>= 5 nodes) using Distance Vector Routing and print least cost & next hop.',
                'resources': [{'label': 'Program 3 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog3.html', 'kind': 'html'}]
            },
            {
                'slNo': 4,
                'title': 'Leaky Bucket Congestion Control',
                'description': 'Implement flow-level traffic shaping by smoothing bursty arrivals into steady outflow using the Leaky Bucket Algorithm in tabular format.',
                'resources': [{'label': 'Program 4 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog4.html', 'kind': 'html'}]
            },
            {
                'slNo': 5,
                'title': "Link State Routing (Dijkstra's Algorithm)",
                'description': 'Find shortest paths from any source node to all destinations (>= 5 nodes) using Link State Routing (Dijkstra) and print least cost & next hop.',
                'resources': [{'label': 'Program 5 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog5.html', 'kind': 'html'}]
            },
            {
                'slNo': 6,
                'title': 'Sliding Window Flow Control Protocol',
                'description': 'Demonstrate frame transmission within window limit, waiting for acknowledgements, window sliding, and retransmission.',
                'resources': [{'label': 'Program 6 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog6.html', 'kind': 'html'}]
            },
            {
                'slNo': 7,
                'title': 'Bit Stuffing & Unstuffing',
                'description': 'Demonstrate bit stuffing and unstuffing with HDLC framing flags to achieve frame synchronization in variable-sized frames.',
                'resources': [{'label': 'Program 7 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog7.html', 'kind': 'html'}]
            },
            {
                'slNo': 8,
                'title': 'Priority Queuing for QoS',
                'description': 'Implement QoS priority queuing using High & Low priority queues with switch-case Enqueue, Dequeue, and Display operations.',
                'resources': [{'label': 'Program 8 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog8.html', 'kind': 'html'}]
            },
            {
                'slNo': 9,
                'title': 'TCP/IP Sockets Client-Server File Transfer',
                'description': "Client requests filename ('sample.txt') over TCP sockets and server returns file contents or a file-not-found error.",
                'resources': [{'label': 'Program 9 (C / C++ / Java / Python)', 'path': 'notes/cn-lab/part-a/cn-prog9.html', 'kind': 'html'}]
            }
        ],
        'partB': [
            {
                'slNo': 1,
                'title': 'Three-Node Simplex Link Simulation (UDP)',
                'description': 'Simulate a 3-node simplex point-to-point network with UDP, vary queue size and bandwidth, and count sent, received, and dropped packets.',
                'resources': [{'label': 'NS-2 Program 1 (Tcl + AWK)', 'path': 'notes/cn-lab/part-b/cn-ns2-prog1.html', 'kind': 'html'}]
            },
            {
                'slNo': 2,
                'title': 'Three-Node Duplex Link Simulation (TCP & ACK)',
                'description': 'Simulate a 3-node duplex network with TCP, vary queue size and bandwidth, and analyze TCP & ACK packets sent, received, and dropped.',
                'resources': [{'label': 'NS-2 Program 2 (Tcl + AWK)', 'path': 'notes/cn-lab/part-b/cn-ns2-prog2.html', 'kind': 'html'}]
            },
            {
                'slNo': 3,
                'title': 'Four-Node Mixed TCP & UDP Flow Simulation',
                'description': 'Simulate 4-node network (n0->n2, n1->n2, n2->n3) with TCP (n0->n3) and UDP (n1->n3), computing UDP, TCP, and ACK statistics.',
                'resources': [{'label': 'NS-2 Program 3 (Tcl + AWK)', 'path': 'notes/cn-lab/part-b/cn-ns2-prog3.html', 'kind': 'html'}]
            },
            {
                'slNo': 4,
                'title': 'Four-Node Ring Topology Simulation (Dual UDP)',
                'description': 'Simulate a 4-node ring topology with two UDP flows (n0->n2 and n1->n3) and evaluate sent, received, and dropped UDP packets.',
                'resources': [{'label': 'NS-2 Program 4 (Tcl + AWK)', 'path': 'notes/cn-lab/part-b/cn-ns2-prog4.html', 'kind': 'html'}]
            },
            {
                'slNo': 5,
                'title': 'Four-Node Star Topology with Central Hub (Dual TCP)',
                'description': 'Simulate a 4-node star topology around a central hub with TCP agents (n0->n2 and n1->n3), evaluating TCP & ACK packet statistics.',
                'resources': [{'label': 'NS-2 Program 5 (Tcl + AWK)', 'path': 'notes/cn-lab/part-b/cn-ns2-prog5.html', 'kind': 'html'}]
            }
        ],
        'evaluation': {
            'cie': '50 Marks (Internal Test: 20 Marks, Weekly Evaluation: 20 Marks, Case Study: 10 Marks)',
            'see': '50 Marks (Conduction, Write-up & Results: 40 Marks, Viva Voce: 10 Marks)'
        }
    }

    CN_LAB_SYLLABUS = {
        'units': [
            {
                'title': 'Part A: Network Protocol Programs in C, C++, Java & Python (Programs 1–9)',
                'topics': 'Internet Checksum; 16-bit CRC-CCITT; Distance Vector Routing; Leaky Bucket Congestion Control; Link State Routing (Dijkstra); Sliding Window Flow Control; Bit Stuffing & Unstuffing; QoS Priority Queuing; TCP/IP Sockets Client-Server File Transfer.'
            },
            {
                'title': 'Part B: Network Simulation Using NS-2 (Programs 1–5)',
                'topics': '3-node simplex UDP; 3-node duplex TCP & ACK analysis; 4-node mixed TCP+UDP flows; 4-node ring topology dual UDP; 4-node star topology around central hub with dual TCP.'
            }
        ],
        'textbook': {
            'title': 'Data Communications and Networking',
            'authors': 'Behrouz A. Forouzan',
            'edition': 'Fifth Edition, 2017',
            'publisher': 'Tata McGraw-Hill'
        },
        'referenceBooks': [
            {
                'title': 'The ns Manual (NS-2 Network Simulator)',
                'authors': 'NS-2 Documentation Project',
                'edition': 'Online Reference (networksimulator2.com/ns2-manual/)',
                'publisher': 'UC Berkeley / USC ISI'
            },
            {
                'title': 'Communication Networks — Fundamental Concepts and Key Architectures',
                'authors': 'Alberto Leon-Garcia & Indra Widjaja',
                'edition': 'Second Edition',
                'publisher': 'Tata McGraw-Hill'
            },
            {
                'title': 'Data and Computer Communications',
                'authors': 'William Stallings',
                'edition': 'Eighth Edition',
                'publisher': 'Pearson Education'
            }
        ],
        'courseOutcomes': [
            {'co': 'CO1', 'text': 'Design and implement the functionalities of different layers of the OSI model.', 'mapping': 'PO: 1, 2, 3, 4, 5, 8, 9, 11 | PSO: 2'},
            {'co': 'CO2', 'text': 'Simulate and analyze the network behavior against different parameters using NS2.', 'mapping': 'PO: 1, 2, 3, 4, 5, 8, 9, 11 | PSO: 2'},
            {'co': 'CO3', 'text': 'Interpret the results and produce the substantial document.', 'mapping': 'PO: 8, 9, 11 | PSO: 2'}
        ],
        'evaluationScheme': {
            'details': [
                {'component': 'CIE — Internal Test', 'marks': 20, 'cos': 'CO1, CO2, CO3'},
                {'component': 'CIE — Weekly Evaluation', 'marks': 20, 'cos': 'CO1, CO2, CO3'},
                {'component': 'CIE — Case Study', 'marks': 10, 'cos': 'CO1, CO2, CO3'},
                {'component': 'SEE — Conduction, Write-up & Viva Voce', 'marks': 50, 'cos': 'CO1, CO2, CO3'}
            ]
        }
    }

    new_subjects = []
    total_registered = 0
    total_size_bytes = 0

    for sid in subjects_order:
        s_scope = scope_data['subjects'].get(sid, {})
        s_existing = existing_subjects_map.get(sid, {})

        s_obj = {
            'id': sid,
            'code': s_scope.get('code', s_existing.get('code', '')),
            'name': s_scope.get('name', s_existing.get('name', '')),
            'shortName': s_scope.get('short_name', s_existing.get('shortName', '')),
            'credits': s_scope.get('credits', s_existing.get('credits', '3:0:0')),
            'contactHours': s_existing.get('contactHours', '45L'),
            'coordinator': s_scope.get('coordinator', s_existing.get('coordinator', '')),
            'prerequisites': s_existing.get('prerequisites', 'NIL'),
            'description': s_scope.get('description', s_existing.get('description', '')),
            'scopeLabel': 'Syllabus Scope',
            'cie1Scope': s_scope.get('cie1_scope_description', s_existing.get('cie1Scope', '')),
            'tags': s_existing.get('tags', ['Core ISE']),
            'status': 'cie1_ready',
            'units': []
        }

        if sid == 'ml-lab':
            s_obj['isLabCourse'] = True
            s_obj['contactHours'] = '15P (2 hrs/week)'
            s_obj['prerequisites'] = 'Python'
            s_obj['scopeLabel'] = 'Lab Coverage'
            s_obj['tags'] = ['Core ISE', 'PCC', 'Laboratory']
            s_obj['lab'] = ML_LAB_SPEC
            s_obj['syllabus'] = ML_LAB_SYLLABUS
        elif sid == 'cn-lab':
            s_obj['isLabCourse'] = True
            s_obj['contactHours'] = '15P (2 hrs/week)'
            s_obj['prerequisites'] = 'NIL'
            s_obj['scopeLabel'] = 'Lab Coverage'
            s_obj['tags'] = ['Core ISE', 'PCC', 'Laboratory']
            s_obj['lab'] = CN_LAB_SPEC
            s_obj['syllabus'] = CN_LAB_SYLLABUS
        else:
            if 'syllabus' in s_existing:
                s_obj['syllabus'] = s_existing['syllabus']
            if 'lab' in s_existing and sid not in ('ml', 'cn'):
                s_obj['lab'] = s_existing['lab']

        in_scope_units = s_scope.get('in_scope_units', [1, 2])
        units_list = []
        recent_dict = RECENT_NOTES_REGISTRY.get(sid, {})

        def build_recent_entry(r_file, r_info):
            r_rel = f"notes/{sid}/recent-notes/{r_file}"
            r_full = os.path.join(REPO_ROOT, r_rel)
            if not os.path.exists(r_full):
                return None
            sz = os.path.getsize(r_full)
            sz_fmt = f"{sz / 1024:.0f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.1f} MB"
            file_id = re.sub(r'[^a-z0-9]+', '-', r_file.lower()).strip('-')
            f_entry = {
                'id': f"{sid}-{file_id}",
                'title': r_info['title'],
                'originalName': r_file,
                'path': r_rel,
                'type': 'pdf',
                'sizeBytes': sz,
                'size': sz_fmt,
                'tag': r_info.get('tag', 'Recent Notes')
            }
            if 'coverageTag' in r_info:
                f_entry['coverageTag'] = r_info['coverageTag']
            if 'scopeTag' in r_info:
                f_entry['scopeTag'] = r_info['scopeTag']
            for src_ext in ['.pptx', '.docx', '.ppt', '.doc']:
                if os.path.exists(r_full.replace('.pdf', src_ext)):
                    f_entry['isConverted'] = True
                    f_entry['originalPath'] = r_rel.replace('.pdf', src_ext)
                    break
            return f_entry

        # --- 0. Course-Wide Complete Notes (Units 1–5, shown at the very top) ---
        course_wide_files = []
        for r_file, r_info in recent_dict.items():
            if r_info.get('unit') == 'Units 1–5':
                entry = build_recent_entry(r_file, r_info)
                if entry:
                    course_wide_files.append(entry)
        if course_wide_files:
            course_wide_files.sort(key=lambda x: natural_sort_key(x['title']))
            units_list.append({
                'unitNumber': 'Units 1–5',
                'title': 'Complete Course Notebooks (All Units 1–5)',
                'topics': 'Course-wide handwritten notebooks covering the complete Units 1–5 syllabus.',
                'isPractice': False,
                'files': course_wide_files
            })

        # --- A. In-Scope Numeric Units (Unit 1, Unit 2, Unit 3 where in CIE-1 scope) ---
        for u_num in in_scope_units:
            scope_u_info = s_scope.get('units', {}).get(str(u_num), {})
            unit_data = {
                'unitNumber': u_num,
                'title': scope_u_info.get('title', f"Unit {u_num}"),
                'topics': ', '.join(scope_u_info.get('topics', []))[:160] + '...',
                'isPractice': False,
                'files': []
            }

            # 1. Interactive HTML Notes (FIRST)
            html_rel = f"notes/{sid}/unit{u_num}/unit-{u_num}-notes.html"
            html_full = os.path.join(REPO_ROOT, html_rel)
            if os.path.exists(html_full):
                sz = os.path.getsize(html_full)
                sz_fmt = f"{sz / 1024:.0f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.1f} MB"
                unit_data['files'].append({
                    'id': f"{sid}-u{u_num}-notes",
                    'title': f"Unit {u_num}: Interactive Notes",
                    'originalName': f"unit-{u_num}-notes.html",
                    'path': html_rel,
                    'type': 'notes',
                    'sizeBytes': sz,
                    'size': sz_fmt,
                    'tag': "Interactive notes"
                })

            # 2. Handwritten Notebook (PDF) (SECOND)
            hw_rel = f"notes/{sid}/unit{u_num}/handwritten/{sid}-unit{u_num}-handwritten.pdf"
            hw_full = os.path.join(REPO_ROOT, hw_rel)
            if os.path.exists(hw_full):
                sz = os.path.getsize(hw_full)
                sz_fmt = f"{sz / 1024:.0f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.1f} MB"
                hw_meta = {
                    'id': f"{sid}-u{u_num}-handwritten-pdf",
                    'title': f"Handwritten notebook (PDF)",
                    'originalName': f"{sid}-unit{u_num}-handwritten.pdf",
                    'path': hw_rel,
                    'type': 'handwritten',
                    'sizeBytes': sz,
                    'size': sz_fmt,
                    'tag': "Vector Handwritten"
                }
                # Check toc.json for page counts
                toc_path = os.path.join(REPO_ROOT, f"notes/{sid}/unit{u_num}/handwritten/toc.json")
                if os.path.exists(toc_path):
                    try:
                        with open(toc_path, 'r', encoding='utf-8') as tf:
                            tdata = json.load(tf)
                            if 'totalPages' in tdata:
                                hw_meta['pages'] = tdata['totalPages']
                    except Exception:
                        pass
                unit_data['files'].append(hw_meta)

            # 3. Recent Notes (THIRD - only files from subject's recent-notes folder assigned to this unit)
            recent_for_unit = []
            for r_file, r_info in recent_dict.items():
                if r_info.get('unit') == u_num:
                    entry = build_recent_entry(r_file, r_info)
                    if entry:
                        recent_for_unit.append(entry)

            # Natural sort recent notes by title
            recent_for_unit.sort(key=lambda x: natural_sort_key(x['title']))
            unit_data['files'].extend(recent_for_unit)

            units_list.append(unit_data)

        # --- B. Standalone Lab Course Structure (ML Lab ISL56 & CN Lab ISL57) ---
        if sid in ('ml-lab', 'cn-lab'):
            def build_lab_asset_entry(f_full, f, custom_title=None, custom_tag=None):
                f_rel = os.path.relpath(f_full, REPO_ROOT).replace('\\', '/')
                sz = os.path.getsize(f_full)
                sz_fmt = f"{sz / 1024:.0f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.1f} MB"
                file_id = f"{sid}-{re.sub(r'[^a-z0-9]+', '-', f.lower()).strip('-')}"
                ext = f.rsplit('.', 1)[-1].lower()
                is_converted = False
                orig_path = None
                ftype = ext
                if f.endswith('.html') and os.path.exists(f_full.replace('.html', '.ipynb')):
                    ftype = 'ipynb'
                    is_converted = True
                    orig_path = f_rel.replace('.html', '.ipynb')
                elif f.endswith('.pdf'):
                    ftype = 'pdf'
                    for src_ext in ['.pptx', '.docx', '.ppt', '.doc']:
                        if os.path.exists(f_full.replace('.pdf', src_ext)):
                            is_converted = True
                            orig_path = f_rel.replace('.pdf', src_ext)
                            break
                entry = {
                    'id': file_id,
                    'title': custom_title or f.replace('-', ' ').replace('_', ' ').title(),
                    'originalName': f,
                    'path': f_rel,
                    'type': ftype,
                    'sizeBytes': sz,
                    'size': sz_fmt
                }
                if custom_tag:
                    entry['tag'] = custom_tag
                if is_converted:
                    entry['isConverted'] = True
                if orig_path:
                    entry['originalPath'] = orig_path
                return entry

            def collect_lab_part(rel_dir, unit_num, unit_title, titles_map, default_tag):
                part_dir = os.path.join(REPO_ROOT, rel_dir)
                if not os.path.exists(part_dir):
                    return
                collected = []
                for f in sorted(os.listdir(part_dir), key=natural_sort_key):
                    if f.endswith(('.html', '.pdf')):
                        t, tag = titles_map.get(f, (None, default_tag))
                        collected.append(build_lab_asset_entry(os.path.join(part_dir, f), f, t, tag))
                if collected:
                    units_list.append({
                        'unitNumber': unit_num,
                        'title': unit_title,
                        'isPractice': False,
                        'files': collected
                    })

            if sid == 'ml-lab':
                part_a_titles = {
                    'part-a-tableau-overview.pdf': ('Tableau Introduction & Overview (Slides 1-4)', 'Part A · Overview'),
                    'part-a-prog1-sales-visualization.pdf': ('Part A Prog 1 - Exploring & Visualizing Sales Data', 'Part A · Prog 1'),
                    'part-a-prog2-customer-purchases.pdf': ('Part A Prog 2 - Customer Purchases Visualizations', 'Part A · Prog 2'),
                    'part-a-prog3-sales-performance.pdf': ('Part A Prog 3 - Analyzing Sales Performance Dashboard', 'Part A · Prog 3')
                }
                part_b_titles = {
                    'ml-prog1.html': ('Program 1 - Wine Quality: Linear & Ridge Regression', 'Part B · Prog 1'),
                    'ml-prog2.html': ('Program 2 - Heart Disease: Binary & Multinomial Logistic Regression', 'Part B · Prog 2'),
                    'ml-prog3.html': ("Program 3 - Parkinson's Disease: KNN & Weighted KNN", 'Part B · Prog 3'),
                    'ml-prog4.html': ('Program 4 - Breast Cancer: PCA + Linear & Kernel SVM', 'Part B · Prog 4'),
                    'ml-prog5.html': ('Program 5 - Human Activity Recognition: Random Forest & Extra Trees', 'Part B · Prog 5'),
                    'ml-prog6.html': ('Program 6 - Spambase Email Filtering: Naive Bayes & Gaussian NB', 'Part B · Prog 6'),
                    'ml-prog7.html': ('Program 7 - Credit Card Default: Class Balancing & Gradient Boosting', 'Part B · Prog 7'),
                    'ml-prog8.html': ('Program 8 - Bank Marketing: Bayesian Classifier vs Logistic Regression', 'Part B · Prog 8'),
                    'ml-prog9.html': ('Program 9 - Handwritten Digits: Baseline & Variant MLP', 'Part B · Prog 9')
                }
                collect_lab_part("notes/ml-lab/part-a", 'Part A', 'Part A — Tableau Visualization Guides & Manuals', part_a_titles, 'Part A')
                collect_lab_part("notes/ml-lab/part-b", 'Part B', 'Part B — Python ML Notebooks & Lab Manuals', part_b_titles, 'Part B')

                datasets_dir = os.path.join(REPO_ROOT, "notes/ml-lab/datasets")
                if os.path.exists(datasets_dir):
                    dataset_meta = {
                        'tableau-sales-dataset.xlsx': ('Part A (Prog 1 & 3) - Tableau Sales Dataset', 'Part A · Prog 1 & 3', 1),
                        'customer-purchases.xlsx': ('Part A (Prog 2) - Customer Purchases Dataset', 'Part A · Prog 2', 2),
                        'winequality-red.csv': ('Part B (Prog 1) - Wine Quality Red Dataset', 'Part B · Prog 1', 3),
                        'heart-disease.csv': ('Part B (Prog 2) - Heart Disease Clinical Dataset', 'Part B · Prog 2', 4),
                        'parkinsons-updrs.csv': ("Part B (Prog 3) - Parkinson's Telemonitoring Dataset", 'Part B · Prog 3', 5),
                        'breast-cancer-wisconsin.csv': ('Part B (Prog 4) - Breast Cancer Diagnostic Dataset', 'Part B · Prog 4', 6),
                        'har-smartphones-dataset.zip': ('Part B (Prog 5) - Human Activity Recognition Dataset (.ZIP)', 'Part B · Prog 5', 7),
                        'spambase.csv': ('Part B (Prog 6) - Spambase Email Dataset', 'Part B · Prog 6', 8),
                        'credit-card-default.csv': ('Part B (Prog 7) - Credit Card Default Dataset', 'Part B · Prog 7', 9),
                        'bank-full.csv': ('Part B (Prog 8) - Bank Marketing Full Dataset', 'Part B · Prog 8', 10),
                        'optical-digits.csv': ('Part B (Prog 9) - Optical Handwritten Digits Dataset', 'Part B · Prog 9', 11)
                    }
                    ds_files = []
                    ordered_names = sorted(os.listdir(datasets_dir), key=lambda fn: (dataset_meta.get(fn, (None, None, 99))[2], natural_sort_key(fn)))
                    for f in ordered_names:
                        fpath = os.path.join(datasets_dir, f)
                        if os.path.isfile(fpath) and not f.startswith('.'):
                            t, tag, _ = dataset_meta.get(f, (f, 'Dataset', 99))
                            ds_files.append(build_lab_asset_entry(fpath, f, t, tag))
                    if ds_files:
                        units_list.append({
                            'unitNumber': 'Datasets',
                            'title': 'Part A & Part B Datasets (One-Click Downloads)',
                            'isPractice': False,
                            'files': ds_files
                        })

                syl_pdf = os.path.join(REPO_ROOT, "notes/ml-lab/syllabus-ml-lab-isl56.pdf")
                if os.path.exists(syl_pdf):
                    units_list.append({
                        'unitNumber': 'Syllabus',
                        'title': 'Official Syllabus Document',
                        'isPractice': False,
                        'files': [build_lab_asset_entry(syl_pdf, 'syllabus-ml-lab-isl56.pdf', 'Machine Learning Lab (ISL56) Official Syllabus Document', 'Syllabus')]
                    })
            elif sid == 'cn-lab':
                cn_a_titles = {
                    'cn-prog1.html': ('Program 1 - Internet Checksum (C / C++ / Java / Python)', 'Part A · Prog 1'),
                    'cn-prog2.html': ('Program 2 - 16-Bit CRC-CCITT (C / C++ / Java / Python)', 'Part A · Prog 2'),
                    'cn-prog3.html': ('Program 3 - Distance Vector Routing (C / C++ / Java / Python)', 'Part A · Prog 3'),
                    'cn-prog4.html': ('Program 4 - Leaky Bucket Congestion Control (C / C++ / Java / Python)', 'Part A · Prog 4'),
                    'cn-prog5.html': ('Program 5 - Link State Routing / Dijkstra (C / C++ / Java / Python)', 'Part A · Prog 5'),
                    'cn-prog6.html': ('Program 6 - Sliding Window Flow Control (C / C++ / Java / Python)', 'Part A · Prog 6'),
                    'cn-prog7.html': ('Program 7 - Bit Stuffing & Unstuffing (C / C++ / Java / Python)', 'Part A · Prog 7'),
                    'cn-prog8.html': ('Program 8 - Priority Queuing for QoS (C / C++ / Java / Python)', 'Part A · Prog 8'),
                    'cn-prog9.html': ('Program 9 - TCP/IP Sockets Client-Server (C / C++ / Java / Python)', 'Part A · Prog 9')
                }
                cn_b_titles = {
                    'part-b-ns2-introduction-overview.pdf': ('NS-2 Introduction, 6-Step Tcl Scripting & Trace Manual (PDF)', 'Part B · Manual'),
                    'cn-ns2-prog1.html': ('NS-2 Program 1 - Three-Node Simplex UDP Simulation', 'Part B · NS-2'),
                    'cn-ns2-prog2.html': ('NS-2 Program 2 - Three-Node Duplex TCP & ACK Simulation', 'Part B · NS-2'),
                    'cn-ns2-prog3.html': ('NS-2 Program 3 - Four-Node Mixed TCP & UDP Flows', 'Part B · NS-2'),
                    'cn-ns2-prog4.html': ('NS-2 Program 4 - Four-Node Ring Topology Dual UDP', 'Part B · NS-2'),
                    'cn-ns2-prog5.html': ('NS-2 Program 5 - Four-Node Star Topology Dual TCP', 'Part B · NS-2')
                }
                collect_lab_part("notes/cn-lab/part-a", 'Part A', 'Part A — Layered Protocols (C, C++, Java & Python)', cn_a_titles, 'Part A')
                collect_lab_part("notes/cn-lab/part-b", 'Part B', 'Part B — NS-2 Network Simulations', cn_b_titles, 'Part B')

        # --- B2. Laboratory Programs & Manuals (integrated courses like SE IPCC) ---
        lab_dir = os.path.join(REPO_ROOT, f"notes/{sid}/lab")
        if os.path.exists(lab_dir):
            lab_files = []
            for root, dirs, files in os.walk(lab_dir):
                for f in sorted(files, key=natural_sort_key):
                    if f.endswith(('.pptx', '.docx', '.ipynb', '.xlsx', '.csv')):
                        continue
                    if f.endswith(('.html', '.pdf')):
                        f_full = os.path.join(root, f)
                        f_rel = os.path.relpath(f_full, REPO_ROOT).replace('\\', '/')
                        sz = os.path.getsize(f_full)
                        sz_fmt = f"{sz / 1024:.0f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.1f} MB"
                        
                        file_id = re.sub(r'[^a-z0-9]+', '-', f.lower()).strip('-')
                        file_id = f"{sid}-{file_id}"

                        ftype = 'ipynb' if f.endswith('.html') and os.path.exists(f_full.replace('.html', '.ipynb')) else 'pdf'
                        is_converted = ftype == 'ipynb'
                        orig_path = f_rel.replace('.html', '.ipynb') if ftype == 'ipynb' else None

                        title = f.replace('-', ' ').replace('_', ' ').replace('.html', '').replace('.pdf', '').title()
                        if 'kanban' in f: title = "Kanban & Agile Sprint Lab Manual"

                        lab_entry = {
                            'id': file_id,
                            'title': title,
                            'originalName': f,
                            'path': f_rel,
                            'type': ftype,
                            'sizeBytes': sz,
                            'size': sz_fmt
                        }
                        if is_converted: lab_entry['isConverted'] = True
                        if orig_path: lab_entry['originalPath'] = orig_path
                        lab_files.append(lab_entry)

            if lab_files:
                units_list.append({
                    'unitNumber': 'Lab',
                    'title': 'Laboratory Manuals, Programs & Notebooks',
                    'isPractice': False,
                    'files': lab_files
                })

        # --- C. Official Syllabus Document ---
        syl_dir = os.path.join(REPO_ROOT, f"notes/{sid}/syllabus")
        if os.path.exists(syl_dir):
            syl_files = []
            for root, dirs, files in os.walk(syl_dir):
                for f in sorted(files, key=natural_sort_key):
                    if f.endswith(('.docx', '.doc')):
                        continue
                    if f.endswith(('.pdf', '.png', '.jpg', '.jpeg', '.webp')):
                        f_full = os.path.join(root, f)
                        f_rel = os.path.relpath(f_full, REPO_ROOT).replace('\\', '/')
                        sz = os.path.getsize(f_full)
                        sz_fmt = f"{sz / 1024:.0f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.1f} MB"
                        
                        file_id = f"{sid}-syllabus-{f.split('.')[0]}"
                        title = f"{s_obj['name']} Official Syllabus Document"
                        syl_files.append({
                            'id': file_id,
                            'title': title,
                            'originalName': f,
                            'path': f_rel,
                            'type': 'pdf' if f.endswith('.pdf') else 'png',
                            'sizeBytes': sz,
                            'size': sz_fmt
                        })
            if syl_files:
                units_list.append({
                    'unitNumber': 'Syllabus',
                    'title': 'Official Syllabus Document',
                    'isPractice': False,
                    'files': syl_files
                })

        # --- D. Solved PYQs Hub ---
        pyq_dir = os.path.join(REPO_ROOT, f"notes/{sid}/pyq")
        if os.path.exists(pyq_dir):
            pyq_files = []
            pyq_html = f"notes/{sid}/pyq/pyq-answers.html"
            if os.path.exists(os.path.join(REPO_ROOT, pyq_html)):
                sz = os.path.getsize(os.path.join(REPO_ROOT, pyq_html))
                pyq_files.append({
                    'id': f"{sid}-pyq-answers",
                    'title': "Solved PYQ Bank (Interactive)",
                    'originalName': "pyq-answers.html",
                    'path': pyq_html,
                    'type': 'pyq',
                    'sizeBytes': sz,
                    'size': f"{sz / 1024:.0f} KB",
                    'tag': "Solved PYQ Bank"
                })
            pyq_hw = f"notes/{sid}/pyq/handwritten/{sid}-pyq-handwritten.pdf"
            if os.path.exists(os.path.join(REPO_ROOT, pyq_hw)):
                sz = os.path.getsize(os.path.join(REPO_ROOT, pyq_hw))
                pyq_files.append({
                    'id': f"{sid}-pyq-handwritten",
                    'title': "Handwritten PYQ Solutions (PDF)",
                    'originalName': f"{sid}-pyq-handwritten.pdf",
                    'path': pyq_hw,
                    'type': 'handwritten',
                    'sizeBytes': sz,
                    'size': f"{sz / 1024:.0f} KB",
                    'tag': "Vector Handwritten"
                })
            if pyq_files:
                units_list.append({
                    'unitNumber': 'PYQ',
                    'title': 'PYQ Bank & Model Answers',
                    'isPractice': True,
                    'files': pyq_files
                })

        # --- E. Practice, Question Banks & Examination Papers ---
        prac_dir = os.path.join(REPO_ROOT, f"notes/{sid}/practice")
        if os.path.exists(prac_dir):
            prac_files = []
            for root, dirs, files in os.walk(prac_dir):
                for f in sorted(files, key=natural_sort_key):
                    if f.endswith(('.docx', '.doc')):
                        continue
                    if f.endswith(('.pdf', '.jpeg', '.jpg', '.png')):
                        f_full = os.path.join(root, f)
                        f_rel = os.path.relpath(f_full, REPO_ROOT).replace('\\', '/')
                        sz = os.path.getsize(f_full)
                        sz_fmt = f"{sz / 1024:.0f} KB" if sz < 1024 * 1024 else f"{sz / (1024 * 1024):.1f} MB"
                        
                        file_id = re.sub(r'[^a-z0-9]+', '-', f.lower()).strip('-')
                        file_id = f"{sid}-{file_id}"
                        title = clean_practice_title(f)
                        tag = "SEE PYQ" if "see" in f.lower() else ("CIE Question Paper" if "cie" in f.lower() else "Question Bank")

                        prac_files.append({
                            'id': file_id,
                            'title': title,
                            'originalName': f,
                            'path': f_rel,
                            'type': 'pdf' if f.endswith('.pdf') else 'image',
                            'sizeBytes': sz,
                            'size': sz_fmt,
                            'tag': tag
                        })
            if prac_files:
                # Sort practice files: CIE first, then SEE
                prac_files.sort(key=lambda x: (0 if 'cie' in x['path'].lower() else 1, natural_sort_key(x['title'])))
                units_list.append({
                    'unitNumber': 'SEE PYQ',
                    'title': 'SEE PYQs, CIE Papers & Question Banks',
                    'isPractice': True,
                    'files': prac_files
                })

        s_obj['units'] = units_list
        new_subjects.append(s_obj)

    # Compute overall statistics
    total_files = sum(len(u['files']) for s in new_subjects for u in s['units'])
    total_size_bytes = sum(f.get('sizeBytes', 0) for s in new_subjects for u in s['units'] for f in u['files'])
    total_size_mb = f"{total_size_bytes / (1024 * 1024):.1f} MB"

    final_data = {
        'subjects': new_subjects,
        **({'scheme': existing_scheme} if existing_scheme is not None else {}),
        'meta': {
            'totalFiles': total_files,
            'totalSize': total_size_mb,
            'totalSizeBytes': total_size_bytes,
            'lastUpdated': '2026-10-10',
            'academicYear': '2026–2027',
            'semester': 'Semester V',
            'department': 'Department of Information Science & Engineering'
        }
    }

    # Strict Mojibake & Subject Title Consistency Audit Before Writing
    mojibake_re = re.compile(r'(Ã[^\s]|[Ââ€Æ’‚])')
    for s in new_subjects:
        sid = s['id']
        for u in s['units']:
            for f in u['files']:
                title = f.get('title', '')
                if mojibake_re.search(title):
                    raise ValueError(f"Mojibake detected in title: {title} ({f['path']})")
                # Cross-subject check
                if sid != 'se' and 'Requirements Engineering' in title:
                    raise ValueError(f"Cross-subject pollution detected: '{title}' in subject '{sid}'!")

    # Write output to data/subjects.js with universal JS export
    subjects_js_file = os.path.join(REPO_ROOT, 'data', 'subjects.js')
    header = """/**
 * SEM 5 · ISE Notes Portal - Official Course Registry & Metadata Single Source of Truth
 * Department of Information Science & Engineering
 * Auto-generated by scripts/sync_subjects_from_folders.py
 */

if (typeof window === 'undefined') {
  var window = typeof global !== 'undefined' ? global : this;
  window.window = window;
}

window.SEM5_DATA = """

    footer = """\n
if (typeof module !== 'undefined' && module.exports) {
  module.exports = window.SEM5_DATA;
}
"""

    js_content = header + json.dumps(final_data, indent=2, ensure_ascii=False) + ";" + footer

    with open(subjects_js_file, 'w', encoding='utf-8') as out_f:
        out_f.write(js_content)

    print(f"\nSuccessfully generated {subjects_js_file}!")
    print(f"Summary:")
    print(f"  Total Subjects: {len(new_subjects)}")
    print(f"  Total Registered Files: {total_files}")
    print(f"  Total Size: {total_size_mb}")
    for s in new_subjects:
        unit_counts = [f"{u['unitNumber']}: {len(u['files'])}f" for u in s['units']]
        total_sub_files = sum(len(u['files']) for u in s['units'])
        print(f"  - [{s['id']}] {s['name']}: {total_sub_files} files ({', '.join(unit_counts)})")

if __name__ == '__main__':
    sync_subjects()
