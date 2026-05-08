"""
Simple Tools for WWII QA System - Calculator functionality
Following tutorial patterns with basic Python functions
"""

from datetime import datetime
from typing import Dict, Any

class SimpleCalculator:
    """Simple calculator tool for WWII historical calculations"""
    
    def __init__(self):
        # Common WWII dates for reference (like tutorial examples)
        self.wwii_dates = {
            "war_start": datetime(1939, 9, 1),
            "pearl_harbor": datetime(1941, 12, 7),
            "d_day": datetime(1944, 6, 6),
            "war_end": datetime(1945, 9, 2),
            "stalingrad_start": datetime(1942, 8, 23),
            "stalingrad_end": datetime(1943, 2, 2)
        }
    
    def calculate_duration(self, query: str) -> Dict[str, Any]:
        """Calculate duration between historical dates"""
        try:
            query_lower = query.lower()
            
            # Battle of Stalingrad duration
            if "stalingrad" in query_lower and ("duration" in query_lower or "long" in query_lower):
                duration = self.wwii_dates["stalingrad_end"] - self.wwii_dates["stalingrad_start"]
                return {
                    "result": f"{duration.days} days",
                    "explanation": f"Battle of Stalingrad lasted from August 23, 1942 to February 2, 1943 = {duration.days} days",
                    "success": True
                }
            
            # Pearl Harbor to D-Day
            elif "pearl harbor" in query_lower and "d-day" in query_lower:
                duration = self.wwii_dates["d_day"] - self.wwii_dates["pearl_harbor"]
                return {
                    "result": f"{duration.days} days",
                    "explanation": f"From Pearl Harbor (Dec 7, 1941) to D-Day (June 6, 1944) = {duration.days} days",
                    "success": True
                }
            
            # Total war duration
            elif "war" in query_lower and ("duration" in query_lower or "long" in query_lower):
                duration = self.wwii_dates["war_end"] - self.wwii_dates["war_start"]
                years = duration.days / 365.25
                return {
                    "result": f"{duration.days} days ({years:.1f} years)",
                    "explanation": f"WWII lasted from September 1, 1939 to September 2, 1945 = {duration.days} days",
                    "success": True
                }
            
            # Basic math evaluation (safe)
            elif any(op in query for op in ['+', '-', '*', '/']):
                # Simple safety check - only allow numbers and basic operators
                allowed_chars = "0123456789+-*/.() "
                if all(c in allowed_chars for c in query.replace(" ", "")):
                    result = eval(query)
                    return {
                        "result": result,
                        "explanation": f"Calculated: {query} = {result}",
                        "success": True
                    }
            
            return {
                "error": "Could not understand the calculation request",
                "success": False
            }
            
        except Exception as e:
            return {
                "error": f"Calculation error: {str(e)}",
                "success": False
            }

class ToolManager:
    """Manages all available tools - simple version"""
    
    def __init__(self):
        self.calculator = SimpleCalculator()
    
    def use_calculator(self, query: str) -> Dict[str, Any]:
        """Use calculator tool"""
        return self.calculator.calculate_duration(query)
    
    def needs_calculation(self, query: str) -> bool:
        """Check if query needs calculation"""
        calc_keywords = [
            "calculate", "duration", "how long", "days", "years", 
            "time between", "lasted", "+", "-", "*", "/"
        ]
        return any(keyword in query.lower() for keyword in calc_keywords)
