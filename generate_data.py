import os
import re
import numpy as np
import pandas as pd
from utils.helper import setup_logger, ensure_directory_exists

logger = setup_logger("generate_data")


def clean_raw_curriculum(excel_path: str) -> pd.DataFrame:
    logger.info("Reading raw curriculum from %s", excel_path)
    df = pd.read_excel(excel_path)

    courses = []
    for idx, row in df.iterrows():
        code = str(row.get("Kode MK", "")).strip()
        name = str(row.get("Mata Kuliah", "")).strip()
        sks = row.get("SKS", 2)
        sem = row.get("Semester", 1)
        stype = str(row.get("Sifat", "W")).strip()
        prereq = str(row.get("Prasyarat", "")).strip()

        if pd.isna(code) or code == "nan" or not code:
            continue

        try:
            sks = int(float(sks))
        except (ValueError, TypeError):
            sks = 2

        try:
            sem = int(float(sem))
        except (ValueError, TypeError):
            sem = 1

        stype = "P" if "P" in stype.upper() else "W"
        prereq = "" if pd.isna(prereq) or prereq == "nan" else prereq

        courses.append({
            "course_code": code,
            "course_name": name,
            "sks": sks,
            "semester": sem,
            "type": stype,
            "prerequisites": prereq
        })

    result_df = pd.DataFrame(courses)
    logger.info("Cleaned curriculum has %d courses", len(result_df))
    return result_df


def assign_prerequisites(courses_df: pd.DataFrame) -> pd.DataFrame:
    return courses_df


def generate_competency_mapping(courses_df: pd.DataFrame) -> pd.DataFrame:
    competencies = [
        "Programming", "Database", "Data Science", "UI/UX",
        "Business Analysis", "Infrastructure", "Security", "Governance"
    ]
    mapping = []
    for _, row in courses_df.iterrows():
        code = row["course_code"]
        name = str(row["course_name"]).lower()

        matched = False
        if any(w in name for w in ["pemrograman", "program", "python", "java", "code", "algoritma", "struktur data", "web"]):
            mapping.append({"course_code": code, "competency_name": "Programming", "weight": 1.0})
            matched = True
        if any(w in name for w in ["basis data", "database", "sql"]):
            mapping.append({"course_code": code, "competency_name": "Database", "weight": 1.0})
            matched = True
        if any(w in name for w in ["data", "mining", "analitik", "statistik", "cerdas", "pakar", "intelijen"]):
            mapping.append({"course_code": code, "competency_name": "Data Science", "weight": 1.0})
            matched = True
        if any(w in name for w in ["interaksi", "desain", "interface", "ux", "ui", "pengalaman"]):
            mapping.append({"course_code": code, "competency_name": "UI/UX", "weight": 1.0})
            matched = True
        if any(w in name for w in ["bisnis", "proses", "analisis", "kebutuhan", "manajemen"]):
            mapping.append({"course_code": code, "competency_name": "Business Analysis", "weight": 1.0})
            matched = True
        if any(w in name for w in ["jaringan", "infrastruktur", "komputer", "cloud", "sistem operasi"]):
            mapping.append({"course_code": code, "competency_name": "Infrastructure", "weight": 1.0})
            matched = True
        if any(w in name for w in ["keamanan", "forensik", "kripto", "security"]):
            mapping.append({"course_code": code, "competency_name": "Security", "weight": 1.0})
            matched = True
        if any(w in name for w in ["tata kelola", "audit", "risiko", "proyek", "kebijakan", "standar"]):
            mapping.append({"course_code": code, "competency_name": "Governance", "weight": 1.0})
            matched = True

        if not matched:
            comp = competencies[hash(code) % len(competencies)]
            mapping.append({"course_code": code, "competency_name": comp, "weight": 0.5})

    return pd.DataFrame(mapping)


def generate_career_mapping() -> pd.DataFrame:
    careers = {
        "Software Engineer": {
            "Programming": 9.0, "Database": 8.0, "Infrastructure": 6.0, "Security": 5.0,
            "UI/UX": 5.0, "Business Analysis": 4.0, "Data Science": 4.0, "Governance": 4.0
        },
        "Data Scientist": {
            "Data Science": 9.0, "Database": 8.0, "Programming": 7.0, "Business Analysis": 5.0,
            "UI/UX": 4.0, "Governance": 4.0, "Security": 3.0, "Infrastructure": 3.0
        },
        "UI/UX Designer": {
            "UI/UX": 9.0, "Business Analysis": 6.0, "Programming": 5.0, "Governance": 4.0,
            "Database": 3.0, "Data Science": 3.0, "Security": 2.0, "Infrastructure": 2.0
        },
        "Business Analyst": {
            "Business Analysis": 9.0, "Governance": 8.0, "Database": 6.0, "UI/UX": 5.0,
            "Programming": 4.0, "Data Science": 4.0, "Security": 4.0, "Infrastructure": 4.0
        },
        "Information Security Specialist": {
            "Security": 9.0, "Infrastructure": 8.0, "Programming": 6.0, "Database": 6.0,
            "Governance": 6.0, "Business Analysis": 4.0, "Data Science": 3.0, "UI/UX": 2.0
        },
        "Network Administrator": {
            "Infrastructure": 9.0, "Security": 8.0, "Database": 5.0, "Programming": 4.0,
            "Governance": 5.0, "Business Analysis": 3.0, "Data Science": 2.0, "UI/UX": 2.0
        }
    }

    rows = []
    for career, comps in careers.items():
        for comp, score in comps.items():
            rows.append({
                "career_track": career,
                "competency_name": comp,
                "importance_score": score
            })

    return pd.DataFrame(rows)


def generate_student_transcripts(courses_df: pd.DataFrame) -> pd.DataFrame:
    np.random.seed(42)
    students = [f"NIM-2100018{i:03d}" for i in range(1, 11)]
    grades = ["A", "A-", "B+", "B", "B-", "C+", "C", "D", "E"]
    weights = [0.25, 0.20, 0.20, 0.15, 0.08, 0.05, 0.04, 0.02, 0.01]

    rows = []
    for nim in students:
        semesters_taken = np.random.randint(4, 7)
        taken_courses = courses_df[courses_df["semester"] <= semesters_taken]
        for _, course in taken_courses.iterrows():
            g = np.random.choice(grades, p=weights)
            rows.append({
                "student_id": nim,
                "course_code": course["course_code"],
                "grade": g,
                "semester_taken": course["semester"]
            })

    return pd.DataFrame(rows)


def main():
    logger.info("Starting FASE 1: Setup & Data Generation...")
    ensure_directory_exists("datasets")

    excel_path = "Mata_Kuliah_Sistem_Informasi_UAD.xlsx"
    if not os.path.exists(excel_path):
        logger.error("Curriculum Excel file '%s' not found!", excel_path)
        return

    courses_df = clean_raw_curriculum(excel_path)
    courses_df = assign_prerequisites(courses_df)

    master_path = os.path.join("datasets", "master_course.csv")
    courses_df.to_csv(master_path, index=False)
    logger.info("Saved %s", master_path)

    comp_df = generate_competency_mapping(courses_df)
    comp_path = os.path.join("datasets", "competency_mapping.csv")
    comp_df.to_csv(comp_path, index=False)
    logger.info("Saved %s", comp_path)

    career_df = generate_career_mapping()
    career_path = os.path.join("datasets", "career_mapping.csv")
    career_df.to_csv(career_path, index=False)
    logger.info("Saved %s", career_path)

    transcript_df = generate_student_transcripts(courses_df)
    transcript_path = os.path.join("datasets", "student_transcript.csv")
    transcript_df.to_csv(transcript_path, index=False)
    logger.info("Saved %s", transcript_path)

    logger.info("FASE 1 Dataset Generation completed successfully.")


if __name__ == "__main__":
    main()
