import streamlit as st
import pandas as pd
import random
import os
import re

st.set_page_config(page_title="IB DP HL Mole Practice", layout="wide")
st.title("IB DP HL Mole & Gas Practice App")

# ------------------------------
# QUESTION BANK (5 questions per sub-topic)
# ------------------------------
question_bank = [
    # Mole & Avogadro (Structure 1.4.1)
    {"topic": "Mole & Avogadro", "difficulty": "Easy", "question": "How many molecules are in 2.0 mol of H2O?", "answer": "1.204e24 molecules"},
    {"topic": "Mole & Avogadro", "difficulty": "Easy", "question": "How many atoms are present in 0.50 mol of CO2?", "answer": "9.03e23 atoms"},
    {"topic": "Mole & Avogadro", "difficulty": "Medium", "question": "A sample contains 3.011×10^24 particles. How many moles are present?", "answer": "5.00 mol"},
    {"topic": "Mole & Avogadro", "difficulty": "Medium", "question": "How many electrons are in 1.0 mol of Na?", "answer": "6.02e23 electrons"},
    {"topic": "Mole & Avogadro", "difficulty": "Hard", "question": "Calculate the number of formula units in 0.75 mol of NaCl.", "answer": "4.515e23 formula units"},

    # Relative Masses (Structure 1.4.2)
    {"topic": "Relative Masses", "difficulty": "Easy", "question": "Calculate Mr of H2SO4 (H=1.01, S=32.07, O=16.00).", "answer": "98.1 g/mol"},
    {"topic": "Relative Masses", "difficulty": "Easy", "question": "Find Mr of Na2CO3 (Na=22.99, C=12.01, O=16.00).", "answer": "105.99 g/mol"},
    {"topic": "Relative Masses", "difficulty": "Medium", "question": "A compound has formula C6H12O6. Find total atoms in 0.25 mol.", "answer": "2.70e24 atoms"},
    {"topic": "Relative Masses", "difficulty": "Medium", "question": "Determine the relative molecular mass of CH3COOH.", "answer": "60.1 g/mol"},
    {"topic": "Relative Masses", "difficulty": "Hard", "question": "Calculate Mr of Fe2O3 (Fe=55.85, O=16.00).", "answer": "159.7 g/mol"},

    # Empirical & Molecular Formula (Structure 1.4.4)
    {"topic": "Empirical & Molecular Formula", "difficulty": "Easy", "question": "A compound contains 40% C, 6.7% H, 53.3% O. Determine empirical formula.", "answer": "CH2O"},
    {"topic": "Empirical & Molecular Formula", "difficulty": "Easy", "question": "Empirical formula = CH2O, Mr = 180. Determine molecular formula.", "answer": "C6H12O6"},
    {"topic": "Empirical & Molecular Formula", "difficulty": "Medium", "question": "Combustion of 0.50 g compound produces 0.88 g CO2 and 0.36 g H2O. Find empirical formula.", "answer": "CH2O"},
    {"topic": "Empirical & Molecular Formula", "difficulty": "Medium", "question": "Compound has 52.2% C, 34.8% O, 13.0% H. Find empirical formula.", "answer": "C2H5O"},
    {"topic": "Empirical & Molecular Formula", "difficulty": "Hard", "question": "Molecular formula of benzene is C6H6. What is the empirical formula?", "answer": "CH"},

    # Concentration (Structure 1.4.5)
    {"topic": "Concentration", "difficulty": "Easy", "question": "Calculate molarity of 0.5 mol NaOH in 250 cm3 solution.", "answer": "2.00 mol/dm3"},
    {"topic": "Concentration", "difficulty": "Easy", "question": "How many grams of NaCl are needed for 500 cm3 of 0.2 mol/dm3 solution (Mr=58.44)?", "answer": "5.84 g"},
    {"topic": "Concentration", "difficulty": "Medium", "question": "10 cm3 of 0.15 mol/dm3 solution is diluted to 100 cm3. Find new concentration.", "answer": "0.015 mol/dm3"},
    {"topic": "Concentration", "difficulty": "Medium", "question": "A solution contains 0.3 g of KCl in 100 cm3. Find molarity (Mr=74.55).", "answer": "0.0402 mol/dm3"},
    {"topic": "Concentration", "difficulty": "Hard", "question": "Convert 2.0 mol/dm3 NaOH solution to g/dm3 (Mr=40).", "answer": "80.0 g/dm3"},

    # Gases & Ideal Gas (Structure 1.4.6 & 1.5)
    {"topic": "Gases & Ideal Gas", "difficulty": "Easy", "question": "Calculate volume of 1 mol ideal gas at STP (Vm=22.7 dm3).", "answer": "22.7 dm3"},
    {"topic": "Gases & Ideal Gas", "difficulty": "Easy", "question": "2 mol O2 occupy 10 dm3 at 300 K. Find pressure using PV=nRT (R=8.31).", "answer": "4.98 atm"},
    {"topic": "Gases & Ideal Gas", "difficulty": "Medium", "question": "Explain why real gases deviate from ideal behavior at low T and high P.", "answer": "Intermolecular forces and particle volume become significant"},
    {"topic": "Gases & Ideal Gas", "difficulty": "Medium", "question": "Calculate the number of moles in 11.35 dm3 of gas at STP (Vm=22.7 dm3).", "answer": "0.500 mol"},
    {"topic": "Gases & Ideal Gas", "difficulty": "Hard", "question": "A balloon contains 0.50 mol He at 1.0 atm and 298 K. Calculate volume (R=0.08206 L·atm/mol·K).", "answer": "12.2 L"}
]

# ------------------------------
# SESSION STATE SETUP
# ------------------------------
if "current_question" not in st.session_state:
    st.session_state.current_question = None
if "correct_count" not in st.session_state:
    st.session_state.correct_count = 0
if "total_attempts" not in st.session_state:
    st.session_state.total_attempts = 0

progress_file = "student_progress.csv"
if os.path.exists(progress_file):
    df_progress = pd.read_csv(progress_file)
else:
    df_progress = pd.DataFrame(columns=["Question", "Topic", "Difficulty", "Student Response", "Correct Answer"])
    df_progress.to_csv(progress_file, index=False)

# ------------------------------
# CHECK ANSWER FUNCTION
# ------------------------------
def check_answer(student_input, correct_answer):
    student_input = student_input.strip()
    correct_answer = correct_answer.strip()
    
    num_unit_pattern = r"([+-]?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*(.*)"
    correct_match = re.match(num_unit_pattern, correct_answer)
    student_match = re.match(num_unit_pattern, student_input)
    
    if correct_match and student_match:
        try:
            correct_value = float(correct_match.group(1))
            student_value = float(student_match.group(1))
        except:
            return False
        
        correct_unit = correct_match.group(2).strip().lower()
        student_unit = student_match.group(2).strip().lower()
        
        if abs(student_value - correct_value)/correct_value <= 0.005:
            if correct_unit == student_unit:
                return True
            else:
                st.warning(f"Units are incorrect. Expected '{correct_unit}'")
                return False
        else:
            return False
    else:
        return student_input.lower() == correct_answer.lower()

# ------------------------------
# NEXT QUESTION FUNCTION
# ------------------------------
def next_question():
    topic_filter = st.sidebar.selectbox("Select Topic", ["All"] + sorted({q["topic"] for q in question_bank}))
    difficulty_filter = st.sidebar.selectbox("Select Difficulty", ["All", "Easy", "Medium", "Hard"])
    
    filtered_questions = question_bank
    if topic_filter != "All":
        filtered_questions = [q for q in filtered_questions if q["topic"] == topic_filter]
    if difficulty_filter != "All":
        filtered_questions = [q for q in filtered_questions if q["difficulty"] == difficulty_filter]
    
    st.session_state.current_question = random.choice(filtered_questions) if filtered_questions else None

# ------------------------------
# DISPLAY CURRENT QUESTION
# ------------------------------
if st.session_state.current_question is None:
    next_question()

q = st.session_state.current_question
st.markdown(f"**Topic:** {q['topic']}  |  **Difficulty:** {q['difficulty']}")
st.markdown(f"**Question:** {q['question']}")

student_input = st.text_input("Type your answer here:")

if st.button("Submit Answer"):
    st.session_state.total_attempts += 1
    if check_answer(student_input, q["answer"]):
        st.session_state.correct_count += 1
        st.success("Correct!")
        student_response = "Correct"
    else:
        st.error(f"Incorrect! Correct answer: {q['answer']}")
        student_response = "Incorrect"
    
    new_entry = pd.DataFrame([{
        "Question": q["question"],
        "Topic": q["topic"],
        "Difficulty": q["difficulty"],
        "Student Response": student_response,
        "Correct Answer": q["answer"]
    }])
    df_progress = pd.concat([df_progress, new_entry], ignore_index=True)
    df_progress.to_csv(progress_file, index=False)
    
    next_question()
    st.experimental_rerun()

st.sidebar.markdown(f"**Correct:** {st.session_state.correct_count} / **Attempts:** {st.session_state.total_attempts}")

# ------------------------------
# RESET PROGRESS BUTTON
# ------------------------------
if st.sidebar.button("Reset Progress"):
    if os.path.exists(progress_file):
        os.remove(progress_file)
    st.session_state.correct_count = 0
    st.session_state.total_attempts = 0
    df_empty = pd.DataFrame(columns=["Question", "Topic", "Difficulty", "Student Response", "Correct Answer"])
    df_empty.to_csv(progress_file, index=False)
    st.success("Progress has been reset. You can start a new session now.")
