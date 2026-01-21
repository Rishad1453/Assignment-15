"""
Heart Disease Database Tool
Provides natural language interface to query heart disease patient data.
"""

import logging
from typing import List, Dict, Any
from .base_db_tool import BaseDatabaseTool
import re

logger = logging.getLogger(__name__)


class HeartDiseaseDBTool(BaseDatabaseTool):
    """
    Tool for querying heart disease patient database.
    Supports queries about patient statistics, risk factors, and demographics.
    """

    def __init__(self, db_path: str = None):
        """
        Initialize HeartDiseaseDBTool.

        Args:
            db_path: Path to heart_disease.db (default: ./databases/heart_disease.db)
        """
        if db_path is None:
            db_path = "./databases/heart_disease.db"

        super().__init__(db_path, "heart_disease_patients")
        self.disease_name = "Heart Disease"

    def query(self, question: str) -> str:
        """
        Process heart disease related questions.

        Args:
            question: User's natural language question

        Returns:
            Natural language response with query results
        """
        logger.info(f"Processing heart disease query: {question}")

        question_lower = question.lower()

        # Query patterns
        if any(word in question_lower for word in ["how many", "total", "count", "number"]):
            return self._handle_count_query(question)

        elif any(word in question_lower for word in ["average", "avg", "mean"]):
            return self._handle_average_query(question)

        elif any(word in question_lower for word in ["distribution", "breakdown", "percentage", "%"]):
            return self._handle_distribution_query(question)

        elif "columns" in question_lower or "fields" in question_lower:
            return self._handle_column_info()

        elif "statistics" in question_lower or "stats" in question_lower:
            return self._handle_statistics_query()

        else:
            return self._handle_generic_query(question)

    def _handle_count_query(self, question: str) -> str:
        """Handle queries about counting records."""
        question_lower = question.lower()

        # Total patients
        if "patient" in question_lower or "record" in question_lower:
            sql = f"SELECT COUNT(*) as total_patients FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results:
                count = results[0]['total_patients']
                return f"There are {count:,} heart disease patients in the database."

        # Patients with disease
        if "disease" in question_lower and "have" in question_lower:
            sql = f"SELECT COUNT(*) as count FROM {self.table_name} WHERE target = 1"
            results = self.execute_sql(sql)
            if results:
                count = results[0]['count']
                total = self.get_row_count()
                percentage = (count / total * 100) if total > 0 else 0
                return f"{count:,} patients ({percentage:.1f}%) have heart disease in the database."

        # By age group
        if "age" in question_lower:
            return self._count_by_age()

        # Default count
        sql = f"SELECT COUNT(*) as total FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            return f"Total records in database: {results[0]['total']:,}"

        return "Unable to process count query."

    def _handle_average_query(self, question: str) -> str:
        """Handle queries about averages and statistics."""
        question_lower = question.lower()

        # Average age
        if "age" in question_lower:
            sql = f"SELECT AVG(age) as avg_age FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_age']:
                avg_age = results[0]['avg_age']
                return f"The average age of patients in the database is {avg_age:.1f} years."

        # Average cholesterol
        if "chol" in question_lower or "cholesterol" in question_lower:
            sql = f"SELECT AVG(chol) as avg_chol FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_chol']:
                avg_chol = results[0]['avg_chol']
                return f"The average cholesterol level is {avg_chol:.1f} mg/dL."

        # Average resting BP
        if "blood pressure" in question_lower or "trestbps" in question_lower:
            sql = f"SELECT AVG(trestbps) as avg_bp FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_bp']:
                avg_bp = results[0]['avg_bp']
                return f"The average resting blood pressure is {avg_bp:.1f} mmHg."

        # Average max heart rate
        if "heart rate" in question_lower or "thalach" in question_lower:
            sql = f"SELECT AVG(thalach) as avg_hr FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_hr']:
                avg_hr = results[0]['avg_hr']
                return f"The average maximum heart rate is {avg_hr:.1f} bpm."

        return "Unable to process average query."

    def _handle_distribution_query(self, question: str) -> str:
        """Handle queries about distribution and breakdown."""
        question_lower = question.lower()

        # Gender distribution
        if "gender" in question_lower or "sex" in question_lower:
            sql = f"SELECT sex, COUNT(*) as count FROM {self.table_name} GROUP BY sex"
            results = self.execute_sql(sql)
            if results:
                total = self.get_row_count()
                response = "Gender distribution:\n"
                for row in results:
                    gender = "Female" if row['sex'] == 0 else "Male"
                    count = row['count']
                    percentage = (count / total * 100) if total > 0 else 0
                    response += f"  {gender}: {count} ({percentage:.1f}%)\n"
                return response.strip()

        # Disease distribution
        if "disease" in question_lower and "distribution" in question_lower:
            sql = f"SELECT target, COUNT(*) as count FROM {self.table_name} GROUP BY target"
            results = self.execute_sql(sql)
            if results:
                total = self.get_row_count()
                response = "Heart disease distribution:\n"
                for row in results:
                    status = "With Disease" if row['target'] == 1 else "No Disease"
                    count = row['count']
                    percentage = (count / total * 100) if total > 0 else 0
                    response += f"  {status}: {count} ({percentage:.1f}%)\n"
                return response.strip()

        # Chest pain type distribution
        if "chest pain" in question_lower or "cp" in question_lower:
            sql = f"SELECT cp, COUNT(*) as count FROM {self.table_name} GROUP BY cp ORDER BY cp"
            results = self.execute_sql(sql)
            if results:
                total = self.get_row_count()
                cp_types = {
                    1: "Typical Angina",
                    2: "Atypical Angina",
                    3: "Non-anginal Pain",
                    4: "Asymptomatic"
                }
                response = "Chest pain type distribution:\n"
                for row in results:
                    cp_type = cp_types.get(row['cp'], f"Type {row['cp']}")
                    count = row['count']
                    percentage = (count / total * 100) if total > 0 else 0
                    response += f"  {cp_type}: {count} ({percentage:.1f}%)\n"
                return response.strip()

        return "Unable to process distribution query."

    def _count_by_age(self) -> str:
        """Count patients by age groups."""
        sql = f"""
        SELECT 
            CASE 
                WHEN age < 40 THEN 'Under 40'
                WHEN age >= 40 AND age < 50 THEN '40-49'
                WHEN age >= 50 AND age < 60 THEN '50-59'
                WHEN age >= 60 THEN '60+'
            END as age_group,
            COUNT(*) as count
        FROM {self.table_name}
        GROUP BY age_group
        ORDER BY age_group
        """
        results = self.execute_sql(sql)
        if results:
            total = self.get_row_count()
            response = "Patient count by age group:\n"
            for row in results:
                count = row['count']
                percentage = (count / total * 100) if total > 0 else 0
                response += f"  {row['age_group']}: {count} ({percentage:.1f}%)\n"
            return response.strip()
        return "Unable to retrieve age distribution."

    def _handle_statistics_query(self) -> str:
        """Return comprehensive statistics about the database."""
        response = f"\n=== Heart Disease Database Statistics ===\n"

        # Total patients
        total = self.get_row_count()
        response += f"Total Patients: {total:,}\n"

        # Disease prevalence
        sql = f"SELECT COUNT(*) as count FROM {self.table_name} WHERE target = 1"
        results = self.execute_sql(sql)
        if results:
            diseased = results[0]['count']
            percentage = (diseased / total * 100) if total > 0 else 0
            response += f"With Heart Disease: {diseased:,} ({percentage:.1f}%)\n"

        # Age statistics
        sql = f"SELECT MIN(age) as min_age, MAX(age) as max_age, AVG(age) as avg_age FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            row = results[0]
            response += f"Age Range: {row['min_age']} - {row['max_age']} years\n"
            response += f"Average Age: {row['avg_age']:.1f} years\n"

        # Gender split
        sql = f"SELECT COUNT(CASE WHEN sex = 1 THEN 1 END) as males, COUNT(CASE WHEN sex = 0 THEN 1 END) as females FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            row = results[0]
            response += f"Male Patients: {row['males']:,}\n"
            response += f"Female Patients: {row['females']:,}\n"

        return response

    def _handle_column_info(self) -> str:
        """Display available columns in the database."""
        col_info = self.get_column_info()
        if col_info:
            response = "Available columns in Heart Disease database:\n"
            for col_name, col_type in col_info.items():
                response += f"  - {col_name} ({col_type})\n"
            return response
        return "Unable to retrieve column information."

    def _handle_generic_query(self, question: str) -> str:
        """Handle generic queries by searching for relevant columns."""
        logger.warning(f"Generic query handler for: {question}")
        return "I can help you analyze heart disease data. Try asking about:\n" \
               "- How many patients with heart disease?\n" \
               "- What's the average age?\n" \
               "- Gender distribution?\n" \
               "- Disease statistics?"
