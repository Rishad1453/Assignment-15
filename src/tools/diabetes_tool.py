"""
Diabetes Database Tool
Provides natural language interface to query diabetes patient data.
"""

import logging
from typing import List, Dict, Any
from .base_db_tool import BaseDatabaseTool

logger = logging.getLogger(__name__)


class DiabetesDBTool(BaseDatabaseTool):
    """
    Tool for querying diabetes patient database.
    Supports queries about patient statistics, risk factors, and demographics.
    """

    def __init__(self, db_path: str = None):
        """
        Initialize DiabetesDBTool.

        Args:
            db_path: Path to diabetes.db (default: ./databases/diabetes.db)
        """
        if db_path is None:
            db_path = "./databases/diabetes.db"

        super().__init__(db_path, "diabetes_patients")
        self.disease_name = "Diabetes"

    def query(self, question: str) -> str:
        """
        Process diabetes related questions.

        Args:
            question: User's natural language question

        Returns:
            Natural language response with query results
        """
        logger.info(f"Processing diabetes query: {question}")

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
                return f"There are {count:,} diabetes patients in the database."

        # Patients with diabetes
        if "diabetes" in question_lower and ("have" in question_lower or "with" in question_lower):
            sql = f"SELECT COUNT(*) as count FROM {self.table_name} WHERE Outcome = 1"
            results = self.execute_sql(sql)
            if results:
                count = results[0]['count']
                total = self.get_row_count()
                percentage = (count / total * 100) if total > 0 else 0
                return f"{count:,} patients ({percentage:.1f}%) have diabetes in the database."

        # Patients without diabetes
        if "without" in question_lower or "no diabetes" in question_lower:
            sql = f"SELECT COUNT(*) as count FROM {self.table_name} WHERE Outcome = 0"
            results = self.execute_sql(sql)
            if results:
                count = results[0]['count']
                total = self.get_row_count()
                percentage = (count / total * 100) if total > 0 else 0
                return f"{count:,} patients ({percentage:.1f}%) do not have diabetes."

        # Default count
        sql = f"SELECT COUNT(*) as total FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            return f"Total records in database: {results[0]['total']:,}"

        return "Unable to process count query."

    def _handle_average_query(self, question: str) -> str:
        """Handle queries about averages and statistics."""
        question_lower = question.lower()

        # Average age (pregnancies as proxy for age in this dataset)
        if "age" in question_lower or "pregnant" in question_lower:
            sql = f"SELECT AVG(Pregnancies) as avg_pregnancies FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_pregnancies']:
                avg_preg = results[0]['avg_pregnancies']
                return f"The average number of pregnancies is {avg_preg:.1f}."

        # Average glucose
        if "glucose" in question_lower:
            sql = f"SELECT AVG(Glucose) as avg_glucose FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_glucose']:
                avg_glucose = results[0]['avg_glucose']
                return f"The average glucose level is {avg_glucose:.1f} mg/dL."

        # Average blood pressure
        if "blood pressure" in question_lower or "bp" in question_lower or "pressure" in question_lower:
            sql = f"SELECT AVG(BloodPressure) as avg_bp FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_bp']:
                avg_bp = results[0]['avg_bp']
                return f"The average blood pressure is {avg_bp:.1f} mmHg."

        # Average skin thickness
        if "skin" in question_lower:
            sql = f"SELECT AVG(SkinThickness) as avg_skin FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_skin']:
                avg_skin = results[0]['avg_skin']
                return f"The average skin thickness is {avg_skin:.1f} mm."

        # Average insulin
        if "insulin" in question_lower:
            sql = f"SELECT AVG(Insulin) as avg_insulin FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_insulin']:
                avg_insulin = results[0]['avg_insulin']
                return f"The average insulin level is {avg_insulin:.1f} mu U/ml."

        # Average BMI
        if "bmi" in question_lower or "body mass" in question_lower:
            sql = f"SELECT AVG(BMI) as avg_bmi FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_bmi']:
                avg_bmi = results[0]['avg_bmi']
                return f"The average BMI is {avg_bmi:.1f}."

        # Average diabetes pedigree
        if "pedigree" in question_lower:
            sql = f"SELECT AVG(DiabetesPedigreeFunction) as avg_dpf FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_dpf']:
                avg_dpf = results[0]['avg_dpf']
                return f"The average Diabetes Pedigree Function is {avg_dpf:.4f}."

        return "Unable to process average query."

    def _handle_distribution_query(self, question: str) -> str:
        """Handle queries about distribution and breakdown."""
        question_lower = question.lower()

        # Diabetes outcome distribution
        if "outcome" in question_lower or ("diabetes" in question_lower and "distribution" in question_lower):
            sql = f"SELECT Outcome, COUNT(*) as count FROM {self.table_name} GROUP BY Outcome"
            results = self.execute_sql(sql)
            if results:
                total = self.get_row_count()
                response = "Diabetes outcome distribution:\n"
                for row in results:
                    status = "Has Diabetes" if row['Outcome'] == 1 else "No Diabetes"
                    count = row['count']
                    percentage = (count / total * 100) if total > 0 else 0
                    response += f"  {status}: {count:,} ({percentage:.1f}%)\n"
                return response.strip()

        return "Unable to process distribution query."

    def _handle_statistics_query(self) -> str:
        """Return comprehensive statistics about the database."""
        response = f"\n=== Diabetes Database Statistics ===\n"

        # Total patients
        total = self.get_row_count()
        response += f"Total Patients: {total:,}\n"

        # Diabetes prevalence
        sql = f"SELECT COUNT(CASE WHEN Outcome = 1 THEN 1 END) as diabetic, COUNT(CASE WHEN Outcome = 0 THEN 1 END) as non_diabetic FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            row = results[0]
            diabetic_pct = (row['diabetic'] / total * 100) if total > 0 else 0
            non_diabetic_pct = (row['non_diabetic'] / total * 100) if total > 0 else 0
            response += f"With Diabetes: {row['diabetic']:,} ({diabetic_pct:.1f}%)\n"
            response += f"Without Diabetes: {row['non_diabetic']:,} ({non_diabetic_pct:.1f}%)\n"

        # Health metrics
        sql = f"""
        SELECT 
            AVG(Glucose) as avg_glucose,
            AVG(BloodPressure) as avg_bp,
            AVG(BMI) as avg_bmi,
            AVG(Insulin) as avg_insulin
        FROM {self.table_name}
        """
        results = self.execute_sql(sql)
        if results:
            row = results[0]
            response += f"\nHealth Metrics:\n"
            response += f"  Average Glucose: {row['avg_glucose']:.1f} mg/dL\n"
            response += f"  Average Blood Pressure: {row['avg_bp']:.1f} mmHg\n"
            response += f"  Average BMI: {row['avg_bmi']:.1f}\n"
            response += f"  Average Insulin: {row['avg_insulin']:.1f} mu U/ml\n"

        return response

    def _handle_column_info(self) -> str:
        """Display available columns in the database."""
        col_info = self.get_column_info()
        if col_info:
            response = "Available columns in Diabetes database:\n"
            for col_name, col_type in col_info.items():
                response += f"  - {col_name} ({col_type})\n"
            return response
        return "Unable to retrieve column information."

    def _handle_generic_query(self, question: str) -> str:
        """Handle generic queries by searching for relevant columns."""
        logger.warning(f"Generic query handler for: {question}")
        return "I can help you analyze diabetes data. Try asking about:\n" \
               "- How many diabetes patients?\n" \
               "- What's the average glucose level?\n" \
               "- Diabetes distribution?\n" \
               "- Average BMI?\n" \
               "- Diabetes statistics?"
