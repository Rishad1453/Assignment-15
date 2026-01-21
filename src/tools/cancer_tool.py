"""
Cancer Database Tool
Provides natural language interface to query cancer patient data.
"""

import logging
from typing import List, Dict, Any
from .base_db_tool import BaseDatabaseTool

logger = logging.getLogger(__name__)


class CancerDBTool(BaseDatabaseTool):
    """
    Tool for querying cancer patient database.
    Supports queries about patient statistics, cancer characteristics, and demographics.
    """

    def __init__(self, db_path: str = None):
        """
        Initialize CancerDBTool.

        Args:
            db_path: Path to cancer.db (default: ./databases/cancer.db)
        """
        if db_path is None:
            db_path = "./databases/cancer.db"

        super().__init__(db_path, "cancer_patients")
        self.disease_name = "Cancer"

    def query(self, question: str) -> str:
        """
        Process cancer related questions.

        Args:
            question: User's natural language question

        Returns:
            Natural language response with query results
        """
        logger.info(f"Processing cancer query: {question}")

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
                return f"There are {count:,} cancer patients in the database."

        # Malignant vs Benign
        if "malignant" in question_lower or "benign" in question_lower:
            sql = f"SELECT Diagnosis, COUNT(*) as count FROM {self.table_name} GROUP BY Diagnosis"
            results = self.execute_sql(sql)
            if results:
                total = self.get_row_count()
                response = "Cancer diagnosis breakdown:\n"
                for row in results:
                    # 1 = Malignant, 0 = Benign
                    diagnosis = "Malignant" if row['Diagnosis'] == 1 else "Benign"
                    count = row['count']
                    percentage = (count / total * 100) if total > 0 else 0
                    response += f"  {diagnosis}: {count:,} ({percentage:.1f}%)\n"
                return response.strip()

        # Default count
        sql = f"SELECT COUNT(*) as total FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            return f"Total records in database: {results[0]['total']:,}"

        return "Unable to process count query."

    def _handle_average_query(self, question: str) -> str:
        """Handle queries about averages and statistics."""
        question_lower = question.lower()

        # Average BMI
        if "bmi" in question_lower:
            sql = f"SELECT AVG(BMI) as avg_bmi FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_bmi']:
                avg_bmi = results[0]['avg_bmi']
                return f"The average BMI is {avg_bmi:.2f}."

        # Average age
        if "age" in question_lower:
            sql = f"SELECT AVG(Age) as avg_age FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_age']:
                avg_age = results[0]['avg_age']
                return f"The average age of cancer patients is {avg_age:.2f} years."

        # Average physical activity
        if "activity" in question_lower or "physical" in question_lower:
            sql = f"SELECT AVG(PhysicalActivity) as avg_activity FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_activity']:
                avg_activity = results[0]['avg_activity']
                return f"The average physical activity level is {avg_activity:.2f}."

        # Average alcohol intake
        if "alcohol" in question_lower:
            sql = f"SELECT AVG(AlcoholIntake) as avg_alcohol FROM {self.table_name}"
            results = self.execute_sql(sql)
            if results and results[0]['avg_alcohol']:
                avg_alcohol = results[0]['avg_alcohol']
                return f"The average alcohol intake is {avg_alcohol:.2f}."

        # Generic radius/texture/area queries - provide info about available metrics
        if "radius" in question_lower or "texture" in question_lower or "area" in question_lower:
            return "This cancer dataset contains patient demographics and risk factors (Age, Gender, BMI, Smoking, GeneticRisk, PhysicalActivity, AlcoholIntake, CancerHistory). For tumor measurement data (radius, texture, area), please use a different dataset."

        return "Unable to process average query."

    def _handle_distribution_query(self, question: str) -> str:
        """Handle queries about distribution and breakdown."""
        question_lower = question.lower()

        # Diagnosis distribution
        if "diagnosis" in question_lower or "malignant" in question_lower or "benign" in question_lower:
            sql = f"SELECT diagnosis, COUNT(*) as count FROM {self.table_name} GROUP BY diagnosis"
            results = self.execute_sql(sql)
            if results:
                total = self.get_row_count()
                response = "Diagnosis distribution:\n"
                for row in results:
                    diagnosis = "Malignant (M)" if row['diagnosis'] == 'M' else "Benign (B)"
                    count = row['count']
                    percentage = (count / total * 100) if total > 0 else 0
                    response += f"  {diagnosis}: {count:,} ({percentage:.1f}%)\n"
                return response.strip()

        return "Unable to process distribution query."

    def _handle_statistics_query(self) -> str:
        """Return comprehensive statistics about the database."""
        response = f"\n=== Cancer Database Statistics ===\n"

        # Total patients
        total = self.get_row_count()
        response += f"Total Patients: {total:,}\n"

        # Diagnosis split
        sql = f"SELECT COUNT(CASE WHEN diagnosis = 'M' THEN 1 END) as malignant, COUNT(CASE WHEN diagnosis = 'B' THEN 1 END) as benign FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            row = results[0]
            mal_pct = (row['malignant'] / total * 100) if total > 0 else 0
            ben_pct = (row['benign'] / total * 100) if total > 0 else 0
            response += f"Malignant Cases: {row['malignant']:,} ({mal_pct:.1f}%)\n"
            response += f"Benign Cases: {row['benign']:,} ({ben_pct:.1f}%)\n"

        # Tumor characteristics
        sql = f"SELECT AVG(radius_mean) as avg_radius, AVG(area_mean) as avg_area, AVG(smoothness_mean) as avg_smooth FROM {self.table_name}"
        results = self.execute_sql(sql)
        if results:
            row = results[0]
            response += f"\nTumor Characteristics:\n"
            response += f"  Average Radius: {row['avg_radius']:.2f} units\n"
            response += f"  Average Area: {row['avg_area']:.2f} sq units\n"
            response += f"  Average Smoothness: {row['avg_smooth']:.4f}\n"

        return response

    def _handle_column_info(self) -> str:
        """Display available columns in the database."""
        col_info = self.get_column_info()
        if col_info:
            response = "Available columns in Cancer database:\n"
            for col_name, col_type in col_info.items():
                response += f"  - {col_name} ({col_type})\n"
            return response
        return "Unable to retrieve column information."

    def _handle_generic_query(self, question: str) -> str:
        """Handle generic queries by searching for relevant columns."""
        logger.warning(f"Generic query handler for: {question}")
        return "I can help you analyze cancer data. Try asking about:\n" \
               "- How many cancer patients?\n" \
               "- Malignant vs benign breakdown?\n" \
               "- Average tumor radius?\n" \
               "- Cancer statistics?"
