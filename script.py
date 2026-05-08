# Create the evaluation files as JSON

baseline_questions = {
    "description": "Baseline questions for WWII QA system evaluation",
    "test_cases": [
        {
            "id": 1,
            "question": "When did World War II begin?",
            "type": "RAG_ONLY",
            "expected_answer": "World War II began on September 1, 1939, when Germany invaded Poland at 4:45 AM.",
            "expected_citations": ["Document chunk covering September 1, 1939 invasion"],
            "manual_verification": {
                "correct_date": "September 1, 1939",
                "correct_event": "German invasion of Poland",
                "source_location": "Origins and Outbreak of War section"
            }
        },
        {
            "id": 2,
            "question": "How long did the Battle of Stalingrad last in days?",
            "type": "RAG_AND_TOOLS",
            "expected_answer": "The Battle of Stalingrad lasted 163 days, from August 23, 1942 to February 2, 1943.",
            "expected_citations": ["Document chunk covering Battle of Stalingrad dates"],
            "expected_tool_use": "calculator for date duration",
            "manual_verification": {
                "start_date": "August 23, 1942",
                "end_date": "February 2, 1943", 
                "duration_days": 163,
                "calculation": "(Feb 2, 1943) - (Aug 23, 1942) = 163 days"
            }
        },
        {
            "id": 3,
            "question": "Calculate the time between Pearl Harbor attack and D-Day landings",
            "type": "TOOL_ONLY",
            "expected_answer": "904 days between December 7, 1941 (Pearl Harbor) and June 6, 1944 (D-Day)",
            "expected_tool_use": "calculator for date calculation",
            "manual_verification": {
                "pearl_harbor_date": "December 7, 1941",
                "d_day_date": "June 6, 1944",
                "duration_days": 912,
                "calculation": "(June 6, 1944) - (December 7, 1941) = 912 days"
            }
        },
        {
            "id": 4,
            "question": "What was Operation Barbarossa?",
            "type": "RAG_ONLY",
            "expected_answer": "Operation Barbarossa was the German invasion of the Soviet Union beginning June 22, 1941, the largest military invasion in history with 3.8 million Axis troops.",
            "expected_citations": ["Document chunk covering Operation Barbarossa"],
            "manual_verification": {
                "operation_name": "Operation Barbarossa",
                "date": "June 22, 1941",
                "description": "German invasion of Soviet Union",
                "scale": "3.8 million troops"
            }
        },
        {
            "id": 5,
            "question": "Who were the main Allied leaders and what countries did they lead?",
            "type": "RAG_ONLY",
            "expected_answer": "Main Allied leaders: Winston Churchill (UK), Franklin D. Roosevelt (USA), Joseph Stalin (USSR), Charles de Gaulle (Free France)",
            "expected_citations": ["Document chunks covering Allied leadership"],
            "manual_verification": {
                "churchill": "British Prime Minister",
                "roosevelt": "US President", 
                "stalin": "Soviet leader",
                "de_gaulle": "Free French leader"
            }
        },
        {
            "id": 6,
            "question": "What were the casualty figures for the Battle of Stalingrad?",
            "type": "RAG_ONLY",
            "expected_answer": "The Battle of Stalingrad cost the Axis 850,000 casualties, while Soviet casualties were also extremely high in one of the bloodiest battles in history.",
            "expected_citations": ["Document chunk covering Stalingrad casualties"],
            "manual_verification": {
                "axis_casualties": "850,000",
                "soviet_casualties": "High but not specified exactly",
                "significance": "One of bloodiest battles in history"
            }
        }
    ]
}

difficult_questions = {
    "description": "Challenging questions that test system limitations",
    "test_cases": [
        {
            "id": 1,
            "question": "What was the economic impact of WWII on post-war Japan's GDP compared to 1939 levels?",
            "type": "DIFFICULT",
            "expected_failure": "RAG retrieval insufficient - document lacks detailed economic statistics",
            "manual_answer": "Japan's post-war economy was devastated, with GDP significantly below 1939 levels, but specific percentages would require additional economic data not in the historical document.",
            "failure_analysis": {
                "rag_limitation": "Document focuses on military/political events, lacks detailed economic data",
                "tool_limitation": "Would need access to historical economic databases",
                "suggested_improvement": "Expand document set to include economic histories"
            }
        },
        {
            "id": 2,
            "question": "How did the strategic bombing campaign affect German civilian morale in specific cities like Hamburg versus Dresden?",
            "type": "DIFFICULT", 
            "expected_failure": "RAG retrieval too general - lacks city-specific morale data",
            "manual_answer": "Both cities suffered devastating bombing, but specific comparative morale studies would require specialized psychological/sociological sources not in the general historical document.",
            "failure_analysis": {
                "rag_limitation": "Document provides general bombing information but lacks detailed city-by-city morale analysis",
                "specificity_issue": "Query requires very specific comparative data",
                "suggested_improvement": "Add specialized sources on civilian experiences and psychological studies"
            }
        },
        {
            "id": 3,
            "question": "Calculate the percentage of Jewish population killed in each occupied European country during the Holocaust",
            "type": "DIFFICULT",
            "expected_failure": "Requires both detailed demographic data and complex calculations not available in the document",
            "manual_answer": "Holocaust statistics varied by country (Poland ~90%, Netherlands ~75%, France ~25%, etc.) but exact calculations require specialized demographic sources.",
            "failure_analysis": {
                "data_limitation": "Document lacks country-specific demographic breakdowns",
                "calculation_complexity": "Requires pre-war population data by country",
                "suggested_improvement": "Integrate Holocaust databases and demographic tools"
            }
        }
    ]
}

# Save the evaluation files as text files
import json

with open("baseline_questions.json", "w", encoding="utf-8") as f:
    json.dump(baseline_questions, f, indent=2)

with open("difficult_questions.json", "w", encoding="utf-8") as f:
    json.dump(difficult_questions, f, indent=2)

print("✅ Evaluation JSON files created")

# Create setup instructions
setup_instructions = """# WWII QA System - Setup Instructions

## 📂 Project Setup

1. **Create project directory:**
   ```
   mkdir wwii_qa_system
   cd wwii_qa_system
   ```

2. **Download all files and organize as:**
   ```
   wwii_qa_system/
   ├── config.yml
   ├── prompts.py
   ├── tools.py
   ├── rag_system.py
   ├── main.py
   ├── app.py
   ├── requirements.txt
   ├── README.md
   ├── evaluation/
   │   ├── baseline_questions.json
   │   └── difficult_questions.json
   └── documents/
       └── WWII-Complete-RAG-Document-Final.pdf
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Optional API Keys (.env file):**
   ```bash
   echo "OPENAI_API_KEY=your_key_here" > .env
   echo "SERPAPI_KEY=your_serpapi_key" >> .env
   ```

5. **Run the system:**
   ```bash
   python app.py
   ```

6. **Access interface:**
   Open browser to: http://127.0.0.1:7860

## 🎯 Ready for KIT719 Submission!
"""

with open("SETUP_INSTRUCTIONS.txt", "w", encoding="utf-8") as f:
    f.write(setup_instructions)

print("✅ Setup instructions created")