import json
import os
from openai import OpenAI
from datetime import datetime


class AIMarketAnalyzer:
    """AI-powered market analysis using OpenAI for trading decisions"""
    
    def __init__(self):
        self.openai = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        
    def analyze_market_conditions(self, pair, market_data, trading_mode):
        """
        Analyze market conditions and provide trading recommendations
        """
        try:
            # Prepare market data for AI analysis
            analysis_prompt = self._prepare_analysis_prompt(pair, market_data, trading_mode)
            
            # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
            # do not change this unless explicitly requested by the user
            response = self.openai.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "system",
                        "content": """You are an expert forex trading analyst. Analyze the provided market data and give trading recommendations.
                        
                        Respond with JSON in this exact format:
                        {
                            "action": "BUY" | "SELL" | "HOLD",
                            "confidence": 0.0-1.0,
                            "risk_level": "LOW" | "MEDIUM" | "HIGH",
                            "entry_price": number,
                            "stop_loss": number,
                            "take_profit": number,
                            "reasoning": "detailed explanation",
                            "technical_signals": ["list", "of", "signals"],
                            "market_sentiment": "BULLISH" | "BEARISH" | "NEUTRAL"
                        }"""
                    },
                    {"role": "user", "content": analysis_prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if content is None:
                raise ValueError("Empty response from OpenAI")
            result = json.loads(content)
            
            # Validate and format the response
            return self._validate_analysis_result(result, trading_mode)
            
        except Exception as e:
            print(f"Error in AI market analysis: {e}")
            return {
                "action": "HOLD",
                "confidence": 0.0,
                "risk_level": "HIGH",
                "reasoning": f"Analysis error: {str(e)}",
                "technical_signals": [],
                "market_sentiment": "NEUTRAL"
            }
    
    def _prepare_analysis_prompt(self, pair, market_data, trading_mode):
        """Prepare the analysis prompt with market data"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        prompt = f"""
        FOREX MARKET ANALYSIS REQUEST
        
        Currency Pair: {pair}
        Analysis Time: {current_time}
        Trading Mode: {trading_mode}
        
        TECHNICAL INDICATORS DATA:
        """
        
        # Add technical indicators from different timeframes
        for timeframe, data in market_data.items():
            if data:
                prompt += f"\n{timeframe.upper()} TIMEFRAME:\n"
                prompt += f"- Current Price: {data.get('current_price', 'N/A')}\n"
                prompt += f"- SMA 20: {data.get('sma_20', 'N/A')}\n"
                prompt += f"- SMA 50: {data.get('sma_50', 'N/A')}\n"
                prompt += f"- RSI: {data.get('rsi', 'N/A')}\n"
                prompt += f"- MACD: {data.get('macd', 'N/A')}\n"
                prompt += f"- MACD Signal: {data.get('macd_signal', 'N/A')}\n"
                prompt += f"- Bollinger Upper: {data.get('bb_upper', 'N/A')}\n"
                prompt += f"- Bollinger Lower: {data.get('bb_lower', 'N/A')}\n"
                prompt += f"- Volatility: {data.get('volatility', 'N/A')}\n"
        
        prompt += f"""
        
        ANALYSIS REQUIREMENTS:
        1. Analyze all timeframes (1h, 4h, 1d) for trend confirmation
        2. Consider RSI for overbought/oversold conditions (>70 overbought, <30 oversold)
        3. Evaluate MACD for momentum and trend changes
        4. Check Bollinger Bands for volatility and price extremes
        5. Assess overall market sentiment and trend direction
        6. Consider trading mode: {trading_mode}
        
        RISK MANAGEMENT:
        - Set appropriate stop loss (1-3% from entry)
        - Set take profit (2-5% from entry for good risk/reward ratio)
        - Consider volatility for position sizing
        
        TRADING RULES:
        - Only recommend BUY if strong bullish signals across timeframes
        - Only recommend SELL if strong bearish signals across timeframes
        - Use HOLD when signals are mixed or unclear
        - Higher confidence (>0.7) requires multiple confirming indicators
        - Lower confidence (<0.5) should result in HOLD recommendation
        """
        
        return prompt
    
    def _validate_analysis_result(self, result, trading_mode):
        """Validate and adjust AI analysis result based on trading mode"""
        try:
            # Ensure required fields exist with defaults
            validated = {
                "action": result.get("action", "HOLD"),
                "confidence": max(0.0, min(1.0, float(result.get("confidence", 0.0)))),
                "risk_level": result.get("risk_level", "MEDIUM"),
                "entry_price": result.get("entry_price", 0.0),
                "stop_loss": result.get("stop_loss", 0.0),
                "take_profit": result.get("take_profit", 0.0),
                "reasoning": result.get("reasoning", "No reasoning provided"),
                "technical_signals": result.get("technical_signals", []),
                "market_sentiment": result.get("market_sentiment", "NEUTRAL")
            }
            
            # Apply trading mode restrictions
            if trading_mode == "BUY_ONLY" and validated["action"] == "SELL":
                validated["action"] = "HOLD"
                validated["reasoning"] += " (SELL signal ignored due to BUY_ONLY mode)"
            elif trading_mode == "SELL_ONLY" and validated["action"] == "BUY":
                validated["action"] = "HOLD"
                validated["reasoning"] += " (BUY signal ignored due to SELL_ONLY mode)"
            
            # Reduce confidence for low-confidence trades
            if validated["confidence"] < 0.6:
                validated["action"] = "HOLD"
                validated["reasoning"] += " (Low confidence - staying out of market)"
            
            return validated
            
        except Exception as e:
            print(f"Error validating analysis result: {e}")
            return {
                "action": "HOLD",
                "confidence": 0.0,
                "risk_level": "HIGH",
                "entry_price": 0.0,
                "stop_loss": 0.0,
                "take_profit": 0.0,
                "reasoning": f"Validation error: {str(e)}",
                "technical_signals": [],
                "market_sentiment": "NEUTRAL"
            }
    
    def get_market_summary(self, pair, analysis_result):
        """Generate a human-readable market summary"""
        try:
            summary_prompt = f"""
            Generate a brief, clear market summary for {pair} based on this analysis:
            
            Action: {analysis_result['action']}
            Confidence: {analysis_result['confidence']:.2f}
            Sentiment: {analysis_result['market_sentiment']}
            Reasoning: {analysis_result['reasoning']}
            
            Provide a 2-3 sentence summary that a trader would understand.
            """
            
            # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
            # do not change this unless explicitly requested by the user
            response = self.openai.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a forex market analyst. Provide clear, concise market summaries."},
                    {"role": "user", "content": summary_prompt}
                ]
            )
            
            content = response.choices[0].message.content
            return content.strip() if content else "Analysis not available."
            
        except Exception as e:
            return f"Market analysis available. Current recommendation: {analysis_result['action']} with {analysis_result['confidence']:.0%} confidence."