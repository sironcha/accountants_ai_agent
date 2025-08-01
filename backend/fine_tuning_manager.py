"""
Fine-Tuning Manager for Accountants AI Agent
Provides tools for managing and optimizing agent performance
"""

import json
import logging
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import sqlite3
import os

from services.openai import OpenAIService
from services.prompt_engineering import PromptEngineeringService
from config.agent_config import AgentConfig

logger = logging.getLogger(__name__)

class FineTuningManager:
    """Manages fine-tuning operations for the AI agent"""
    
    def __init__(self, db_path: str = "fine_tuning_data.db"):
        self.config = AgentConfig()
        self.openai_service = OpenAIService()
        self.prompt_engineer = PromptEngineeringService()
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize fine-tuning database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create fine-tuning experiments table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fine_tuning_experiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                experiment_name TEXT NOT NULL,
                parameters TEXT NOT NULL,
                prompt_template TEXT,
                response_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active'
            )
        """)
        
        # Create performance metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                experiment_id INTEGER,
                query TEXT NOT NULL,
                response TEXT NOT NULL,
                latency INTEGER,
                user_rating INTEGER,
                success BOOLEAN,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (experiment_id) REFERENCES fine_tuning_experiments (id)
            )
        """)
        
        # Create A/B test results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ab_test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_name TEXT NOT NULL,
                variant_a_id INTEGER,
                variant_b_id INTEGER,
                winner TEXT,
                confidence_level REAL,
                total_tests INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (variant_a_id) REFERENCES fine_tuning_experiments (id),
                FOREIGN KEY (variant_b_id) REFERENCES fine_tuning_experiments (id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    def create_experiment(
        self,
        experiment_name: str,
        parameters: Dict[str, Any],
        prompt_template: str = None,
        response_type: str = None
    ) -> int:
        """Create a new fine-tuning experiment"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO fine_tuning_experiments 
            (experiment_name, parameters, prompt_template, response_type)
            VALUES (?, ?, ?, ?)
        """, (
            experiment_name,
            json.dumps(parameters),
            prompt_template,
            response_type
        ))
        
        experiment_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Created experiment: {experiment_name} (ID: {experiment_id})")
        return experiment_id
    
    def record_performance(
        self,
        experiment_id: int,
        query: str,
        response: str,
        latency: int,
        user_rating: int = None,
        success: bool = True
    ):
        """Record performance metrics for an experiment"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO performance_metrics 
            (experiment_id, query, response, latency, user_rating, success)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (experiment_id, query, response, latency, user_rating, success))
        
        conn.commit()
        conn.close()
    
    def get_experiment_performance(self, experiment_id: int) -> Dict[str, Any]:
        """Get performance metrics for an experiment"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                AVG(latency) as avg_latency,
                COUNT(*) as total_queries,
                AVG(user_rating) as avg_rating,
                SUM(CASE WHEN success THEN 1 ELSE 0 END) as successful_queries,
                COUNT(*) as total_queries
            FROM performance_metrics 
            WHERE experiment_id = ?
        """, (experiment_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "avg_latency": result[0],
                "total_queries": result[1],
                "avg_rating": result[2],
                "success_rate": result[3] / result[4] if result[4] > 0 else 0
            }
        return {}
    
    def run_ab_test(
        self,
        test_name: str,
        variant_a_params: Dict[str, Any],
        variant_b_params: Dict[str, Any],
        test_queries: List[str],
        iterations: int = 10
    ) -> Dict[str, Any]:
        """Run A/B test between two parameter configurations"""
        
        # Create experiments for both variants
        variant_a_id = self.create_experiment(
            f"{test_name}_variant_a",
            variant_a_params
        )
        
        variant_b_id = self.create_experiment(
            f"{test_name}_variant_b", 
            variant_b_params
        )
        
        # Run tests
        variant_a_scores = []
        variant_b_scores = []
        
        for i in range(iterations):
            for query in test_queries:
                # Test variant A
                start_time = time.time()
                result_a = await self.openai_service.generate_fine_tuned_response(
                    query, {}, custom_parameters=variant_a_params
                )
                latency_a = int((time.time() - start_time) * 1000)
                
                self.record_performance(
                    variant_a_id, query, 
                    result_a.get("response_text", ""), 
                    latency_a, 
                    success=result_a.get("success", False)
                )
                
                if result_a.get("success"):
                    variant_a_scores.append(latency_a)
                
                # Test variant B
                start_time = time.time()
                result_b = await self.openai_service.generate_fine_tuned_response(
                    query, {}, custom_parameters=variant_b_params
                )
                latency_b = int((time.time() - start_time) * 1000)
                
                self.record_performance(
                    variant_b_id, query,
                    result_b.get("response_text", ""),
                    latency_b,
                    success=result_b.get("success", False)
                )
                
                if result_b.get("success"):
                    variant_b_scores.append(latency_b)
        
        # Calculate results
        avg_a = sum(variant_a_scores) / len(variant_a_scores) if variant_a_scores else 0
        avg_b = sum(variant_b_scores) / len(variant_b_scores) if variant_b_scores else 0
        
        winner = "variant_a" if avg_a < avg_b else "variant_b"
        confidence_level = self._calculate_confidence(variant_a_scores, variant_b_scores)
        
        # Store A/B test results
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO ab_test_results 
            (test_name, variant_a_id, variant_b_id, winner, confidence_level, total_tests)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (test_name, variant_a_id, variant_b_id, winner, confidence_level, len(test_queries) * iterations))
        
        conn.commit()
        conn.close()
        
        return {
            "test_name": test_name,
            "variant_a_avg_latency": avg_a,
            "variant_b_avg_latency": avg_b,
            "winner": winner,
            "confidence_level": confidence_level,
            "total_tests": len(test_queries) * iterations
        }
    
    def _calculate_confidence(self, scores_a: List[float], scores_b: List[float]) -> float:
        """Calculate confidence level for A/B test results"""
        if not scores_a or not scores_b:
            return 0.0
        
        # Simple confidence calculation based on difference in means
        mean_a = sum(scores_a) / len(scores_a)
        mean_b = sum(scores_b) / len(scores_b)
        
        # Calculate standard error
        var_a = sum((x - mean_a) ** 2 for x in scores_a) / len(scores_a)
        var_b = sum((x - mean_b) ** 2 for x in scores_b) / len(scores_b)
        
        se = (var_a / len(scores_a) + var_b / len(scores_b)) ** 0.5
        
        if se == 0:
            return 1.0
        
        # Calculate z-score
        z_score = abs(mean_a - mean_b) / se
        
        # Convert to confidence level (simplified)
        confidence = min(0.99, z_score / 3.0)
        return confidence
    
    def optimize_parameters(
        self,
        test_queries: List[str],
        base_parameters: Dict[str, Any],
        optimization_target: str = "latency"
    ) -> Dict[str, Any]:
        """Optimize parameters based on test results"""
        
        best_params = base_parameters.copy()
        best_score = float('inf')
        
        # Test different temperature values
        for temp in [0.1, 0.2, 0.3, 0.4, 0.5]:
            params = base_parameters.copy()
            params["temperature"] = temp
            
            experiment_id = self.create_experiment(
                f"temp_optimization_{temp}",
                params
            )
            
            total_latency = 0
            successful_queries = 0
            
            for query in test_queries:
                start_time = time.time()
                result = await self.openai_service.generate_fine_tuned_response(
                    query, {}, custom_parameters=params
                )
                latency = int((time.time() - start_time) * 1000)
                
                self.record_performance(
                    experiment_id, query,
                    result.get("response_text", ""),
                    latency,
                    success=result.get("success", False)
                )
                
                if result.get("success"):
                    total_latency += latency
                    successful_queries += 1
            
            if successful_queries > 0:
                avg_latency = total_latency / successful_queries
                if avg_latency < best_score:
                    best_score = avg_latency
                    best_params = params
        
        logger.info(f"Optimized parameters: {best_params} (score: {best_score})")
        return best_params
    
    def generate_fine_tuning_report(self, experiment_id: int = None) -> Dict[str, Any]:
        """Generate comprehensive fine-tuning report"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if experiment_id:
            # Single experiment report
            cursor.execute("""
                SELECT experiment_name, parameters, created_at, status
                FROM fine_tuning_experiments 
                WHERE id = ?
            """, (experiment_id,))
            
            experiment = cursor.fetchone()
            if not experiment:
                return {"error": "Experiment not found"}
            
            performance = self.get_experiment_performance(experiment_id)
            
            report = {
                "experiment_id": experiment_id,
                "experiment_name": experiment[0],
                "parameters": json.loads(experiment[1]),
                "created_at": experiment[2],
                "status": experiment[3],
                "performance": performance
            }
        else:
            # Overall report
            cursor.execute("""
                SELECT id, experiment_name, created_at, status
                FROM fine_tuning_experiments
                ORDER BY created_at DESC
                LIMIT 10
            """)
            
            experiments = cursor.fetchall()
            
            report = {
                "total_experiments": len(experiments),
                "recent_experiments": [
                    {
                        "id": exp[0],
                        "name": exp[1],
                        "created_at": exp[2],
                        "status": exp[3]
                    }
                    for exp in experiments
                ]
            }
        
        conn.close()
        return report

# Example usage and testing
async def main():
    """Example usage of the fine-tuning manager"""
    
    manager = FineTuningManager()
    
    # Test queries for optimization
    test_queries = [
        "What are the tax benefits of forming an LLC?",
        "How do I calculate quarterly tax payments?",
        "What deductions can I take for my home office?",
        "Should I choose S-Corp or LLC for my business?",
        "How do I handle business expenses for tax purposes?"
    ]
    
    # Create baseline experiment
    baseline_params = {
        "temperature": 0.3,
        "max_tokens": 1000,
        "top_p": 0.9
    }
    
    baseline_id = manager.create_experiment("baseline", baseline_params)
    
    # Test baseline performance
    for query in test_queries:
        start_time = time.time()
        result = await manager.openai_service.generate_fine_tuned_response(
            query, {}, custom_parameters=baseline_params
        )
        latency = int((time.time() - start_time) * 1000)
        
        manager.record_performance(
            baseline_id, query,
            result.get("response_text", ""),
            latency,
            success=result.get("success", False)
        )
    
    # Optimize parameters
    optimized_params = manager.optimize_parameters(test_queries, baseline_params)
    
    # Run A/B test
    ab_results = manager.run_ab_test(
        "temperature_comparison",
        {"temperature": 0.1, "max_tokens": 1000},
        {"temperature": 0.5, "max_tokens": 1000},
        test_queries,
        iterations=5
    )
    
    # Generate report
    report = manager.generate_fine_tuning_report()
    
    print("Fine-tuning results:")
    print(json.dumps(report, indent=2))
    print(f"A/B test results: {ab_results}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main()) 