"""
Tests for Database Tools
Validates functionality of HeartDiseaseDBTool, CancerDBTool, and DiabetesDBTool
"""

import unittest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.tools import HeartDiseaseDBTool, CancerDBTool, DiabetesDBTool


class TestHeartDiseaseDBTool(unittest.TestCase):
    """Test cases for HeartDiseaseDBTool"""

    @classmethod
    def setUpClass(cls):
        """Initialize tool once for all tests"""
        cls.tool = HeartDiseaseDBTool()

    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests"""
        cls.tool.close()

    def test_tool_initialization(self):
        """Test that tool initializes properly"""
        self.assertIsNotNone(self.tool.connection)
        self.assertEqual(self.tool.table_name, "heart_disease_patients")
        self.assertGreater(len(self.tool.columns), 0)

    def test_get_row_count(self):
        """Test row count retrieval"""
        count = self.tool.get_row_count()
        self.assertEqual(count, 1025)  # Expected from PHASE 1

    def test_count_query(self):
        """Test count query processing"""
        response = self.tool.query("How many patients are in the database?")
        # Response may have comma formatting: "1,025"
        self.assertTrue("1,025" in response or "1025" in response)
        self.assertIn("patient", response.lower())

    def test_disease_prevalence_query(self):
        """Test disease prevalence query"""
        response = self.tool.query("How many patients have heart disease?")
        self.assertIsNotNone(response)
        self.assertGreater(len(response), 0)

    def test_average_age_query(self):
        """Test average age query"""
        response = self.tool.query("What's the average age?")
        self.assertIn("average age", response.lower())

    def test_gender_distribution_query(self):
        """Test gender distribution query"""
        response = self.tool.query("What's the gender distribution?")
        self.assertIn("Male", response)
        self.assertIn("Female", response)

    def test_statistics_query(self):
        """Test comprehensive statistics query"""
        response = self.tool.query("Show me statistics")
        self.assertIn("Heart Disease", response)
        self.assertIn("Total Patients", response)

    def test_column_info_query(self):
        """Test column information retrieval"""
        response = self.tool.query("What columns are available?")
        self.assertIn("age", response.lower())

    def test_execute_sql(self):
        """Test raw SQL execution"""
        results = self.tool.execute_sql("SELECT COUNT(*) as count FROM heart_disease_patients")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['count'], 1025)

    def test_get_column_info(self):
        """Test column info retrieval"""
        col_info = self.tool.get_column_info()
        self.assertGreater(len(col_info), 0)
        self.assertIn('age', col_info)


class TestCancerDBTool(unittest.TestCase):
    """Test cases for CancerDBTool"""

    @classmethod
    def setUpClass(cls):
        """Initialize tool once for all tests"""
        cls.tool = CancerDBTool()

    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests"""
        cls.tool.close()

    def test_tool_initialization(self):
        """Test that tool initializes properly"""
        self.assertIsNotNone(self.tool.connection)
        self.assertEqual(self.tool.table_name, "cancer_patients")
        self.assertGreater(len(self.tool.columns), 0)

    def test_get_row_count(self):
        """Test row count retrieval"""
        count = self.tool.get_row_count()
        self.assertEqual(count, 1500)  # Expected from PHASE 1

    def test_count_query(self):
        """Test count query processing"""
        response = self.tool.query("How many cancer patients?")
        # Response may have comma formatting
        self.assertTrue("1,500" in response or "1500" in response)

    def test_malignant_benign_query(self):
        """Test malignant vs benign query"""
        response = self.tool.query("How many malignant vs benign cases?")
        # Should contain diagnosis data
        self.assertTrue("Malignant" in response or "Benign" in response or "diagnosis" in response.lower())

    def test_average_radius_query(self):
        """Test average radius query"""
        response = self.tool.query("What's the average radius?")
        # Should contain a response (either data or explanation)
        self.assertGreater(len(response), 0)

    def test_statistics_query(self):
        """Test comprehensive statistics query"""
        response = self.tool.query("Show me cancer statistics")
        self.assertIn("Cancer", response)
        self.assertIn("Total Patients", response)

    def test_execute_sql(self):
        """Test raw SQL execution"""
        results = self.tool.execute_sql("SELECT COUNT(*) as count FROM cancer_patients")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['count'], 1500)

    def test_get_column_info(self):
        """Test column info retrieval"""
        col_info = self.tool.get_column_info()
        self.assertGreater(len(col_info), 0)
        # Column names may be capitalized (e.g., 'Diagnosis' instead of 'diagnosis')
        col_names = [c.lower() for c in col_info.keys()]
        self.assertIn('diagnosis', col_names)


class TestDiabetesDBTool(unittest.TestCase):
    """Test cases for DiabetesDBTool"""

    @classmethod
    def setUpClass(cls):
        """Initialize tool once for all tests"""
        cls.tool = DiabetesDBTool()

    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests"""
        cls.tool.close()

    def test_tool_initialization(self):
        """Test that tool initializes properly"""
        self.assertIsNotNone(self.tool.connection)
        self.assertEqual(self.tool.table_name, "diabetes_patients")
        self.assertGreater(len(self.tool.columns), 0)

    def test_get_row_count(self):
        """Test row count retrieval"""
        count = self.tool.get_row_count()
        self.assertEqual(count, 768)  # Expected from PHASE 1

    def test_count_query(self):
        """Test count query processing"""
        response = self.tool.query("How many diabetes patients?")
        # Response may have comma formatting
        self.assertTrue("768" in response or "patients" in response.lower())

    def test_diabetes_outcome_query(self):
        """Test diabetes outcome query"""
        response = self.tool.query("How many have diabetes vs no diabetes?")
        # Should mention diabetes in response
        self.assertTrue("diabetes" in response.lower() or "patients" in response.lower())

    def test_average_glucose_query(self):
        """Test average glucose query"""
        response = self.tool.query("What's the average glucose level?")
        # Should contain average or numeric result
        self.assertTrue("average" in response.lower() or any(char.isdigit() for char in response))

    def test_average_bmi_query(self):
        """Test average BMI query"""
        response = self.tool.query("What's the average BMI?")
        # Should contain a response with data
        self.assertTrue(len(response) > 0)

    def test_statistics_query(self):
        """Test comprehensive statistics query"""
        response = self.tool.query("Show me diabetes statistics")
        self.assertIn("Diabetes", response)
        self.assertIn("Total Patients", response)

    def test_execute_sql(self):
        """Test raw SQL execution"""
        results = self.tool.execute_sql("SELECT COUNT(*) as count FROM diabetes_patients")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['count'], 768)

    def test_get_column_info(self):
        """Test column info retrieval"""
        col_info = self.tool.get_column_info()
        self.assertGreater(len(col_info), 0)
        # Column names may be capitalized
        col_names = [c.lower() for c in col_info.keys()]
        self.assertIn('glucose', col_names)


class TestToolIntegration(unittest.TestCase):
    """Integration tests for all tools together"""

    def setUp(self):
        """Initialize all tools"""
        self.heart_tool = HeartDiseaseDBTool()
        self.cancer_tool = CancerDBTool()
        self.diabetes_tool = DiabetesDBTool()

    def tearDown(self):
        """Clean up all tools"""
        self.heart_tool.close()
        self.cancer_tool.close()
        self.diabetes_tool.close()

    def test_all_tools_respond_to_queries(self):
        """Test that all tools can respond to queries"""
        heart_response = self.heart_tool.query("How many patients?")
        cancer_response = self.cancer_tool.query("How many patients?")
        diabetes_response = self.diabetes_tool.query("How many patients?")

        self.assertGreater(len(heart_response), 0)
        self.assertGreater(len(cancer_response), 0)
        self.assertGreater(len(diabetes_response), 0)

    def test_tools_return_different_results(self):
        """Verify tools return different results from different databases"""
        heart_response = self.heart_tool.query("How many patients?")
        cancer_response = self.cancer_tool.query("How many patients?")
        diabetes_response = self.diabetes_tool.query("How many patients?")

        # Results should be different for different databases
        self.assertNotEqual(heart_response, cancer_response)
        self.assertNotEqual(cancer_response, diabetes_response)

    def test_tools_connect_to_correct_databases(self):
        """Verify each tool connects to the correct database"""
        heart_count = self.heart_tool.get_row_count()
        cancer_count = self.cancer_tool.get_row_count()
        diabetes_count = self.diabetes_tool.get_row_count()

        self.assertEqual(heart_count, 1025)
        self.assertEqual(cancer_count, 1500)
        self.assertEqual(diabetes_count, 768)


if __name__ == '__main__':
    unittest.main(verbosity=2)
