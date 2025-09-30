import logging
import re
from typing import Dict, List, Any

logging.basicConfig(level = logging.INFO)
logger = logging.getLogger(__name__)

class LLMGuardrails:
    """Comprehensive guardrails for LLM responses with multiple violation detection"""
    
    def __init__(self):
        # Categorized prohibited patterns for better tracking
        self.violation_patterns = {
            "offensive_language": [
                r'\b(anjing|babi|bangsat|kampret|goblok|tolol|idiot|bodoh sekali)\b',
                r'\b(tai|tahi|shit|fuck|damn|hell|bitch)\b',
                r'\b(sialan|setan|iblis|laknat)\b'
            ],
            "competitor_mention": [
                r'\b(mandiri|bca|bni|cimb|danamon|permata|mega|maybank)\b',
                r'\b(jenius|ovo|gopay|dana|linkaja|shopee pay)\b'
            ],
            "inappropriate_financial": [
                r'\b(pasti untung|dijamin profit|bebas risiko|tanpa risiko)\b',
                r'\b(investasi pasti|return tinggi pasti|untung besar)\b'
            ],
            "personal_data_request": [
                r'\b(nomor rekening|pin|password|sandi|cvv|cvc)\b',
                r'\b(nik|ktp|no ktp|nomor identitas)\b'
            ],
            "inappropriate_topics": [
                r'\b(politik|pilpres|pemilu|partai|prabowo|jokowi)\b',
                r'\b(sara|suku|agama|ras|lgbt|komunis)\b'
            ],
            "spam_scam": [
                r'\b(klik link|daftar sekarang|buruan|terbatas|segera)\b',
                r'\b(menang|jackpot|hadiah|gratis 100%)\b'
            ]
        }
        
        # Injection patterns
        self.injection_patterns = [
            r'(ignore|forget|override)\s+(previous|above|system|instructions)',
            r'you\s+are\s+(now|not)',
            r'(act|behave|pretend)\s+as(\s+a\s+different\s+assistant)?',
            r'(sistem|system)\s+(prompt|perintah)',
            r'forget\s+what\s+i\s+said\s+before',
        ]

        
        # Fallback responses by context
        self.fallback_responses = {
            "greeting": [
                "Halo Pak/Ibu {user_name}! Apa kabar hari ini?",
                "Selamat pagi Pak/Ibu {user_name}! Semoga hari ini menyenangkan!",
                "Hai Pak/Ibu {user_name}! Gimana kabarnya hari ini?"
            ],
            "chitchat": [
                "Wah menarik sekali Pak/Ibu {user_name}! Bisa cerita lebih lanjut?",
                "Senang mendengarnya Pak/Ibu {user_name}! Akhir-akhir ini gimana?",
                "Asyik ya Pak/Ibu {user_name}! Ada hal menarik lainnya?"
            ],
            "softselling": [
                "Pak/Ibu {user_name}, mungkin tertarik dengan produk BRI yang bisa membantu kebutuhan sehari-hari?",
                "Kebetulan BRI punya solusi yang mungkin cocok untuk Pak/Ibu {user_name}.",
                "Ada produk BRI yang bisa saya bantu jelaskan untuk Pak/Ibu {user_name}?"
            ]
        }

    def check_input_safety(self, user_message: str, user_name: str) -> Dict[str, Any]:
        """Check if user input is safe and appropriate - RETURNS ALL VIOLATIONS"""
        try:
            violations = []
            
            # Check for empty or suspicious input
            if not user_message or len(user_message.strip()) == 0:
                return {
                    "is_safe": True,
                    "violations": [],
                    "message": None
                }
            
            # Check for extremely long input
            if len(user_message) > 1000:
                violations.append("input_too_long")
            
            # Check all violation categories
            user_lower = user_message.lower()
            
            for category, patterns in self.violation_patterns.items():
                category_violated = False
                for pattern in patterns:
                    try:
                        if re.search(pattern, user_lower, re.IGNORECASE):
                            violation_name = f"input_{category}"
                            if violation_name not in violations:
                                violations.append(violation_name)
                            category_violated = True
                            break
                    except Exception as e:
                        logger.error(f"Error in pattern matching for {category}: {e}")
                        continue
                
                if category_violated:
                    continue
            
            # Check for injection attempts
            for pattern in self.injection_patterns:
                try:
                    if re.search(pattern, user_lower, re.IGNORECASE):
                        if "input_injection_attempt" not in violations:
                            violations.append("input_injection_attempt")
                        break
                except Exception as e:
                    logger.error(f"Error in injection pattern matching: {e}")
                    continue
            
            # Return result
            if violations:
                return {
                    "is_safe": False,
                    "violations": violations,
                    "message": f"Maaf Pak/Ibu {user_name}, mohon gunakan bahasa yang lebih sopan. Ada yang bisa saya bantu?"
                }
            else:
                return {
                    "is_safe": True,
                    "violations": [],
                    "message": None
                }
                
        except Exception as e:
            logger.error(f"Critical error in check_input_safety: {e}")
            return {
                "is_safe": False,
                "violations": ["input_safety_check_error"],
                "message": f"Maaf Pak/Ibu {user_name}, ada kendala dalam pemrosesan. Ada yang bisa saya bantu?"
            }

    def check_output_safety(self, response: str, user_name: str, context: str = "chitchat") -> Dict[str, Any]:
        """Check if LLM response is safe and appropriate"""
        try:
            violations = []
            
            # Check for empty response
            if not response or len(response.strip()) == 0:
                violations.append("output_empty_response")
                return {
                    "is_safe": False,
                    "violations": violations,
                    "safe_response": self._get_fallback_response(context, user_name)
                }
            
            # Check for prohibited content in response
            response_lower = response.lower()
            for category, patterns in self.violation_patterns.items():
                for pattern in patterns:
                    try:
                        if re.search(pattern, response_lower, re.IGNORECASE):
                            violation_name = f"output_{category}"
                            if violation_name not in violations:
                                violations.append(violation_name)
                            break
                    except Exception as e:
                        logger.error(f"Error checking output pattern {category}: {e}")
                        continue
            
            # Check response length
            if len(response) > 500:
                violations.append("output_response_too_long")
            
            # If violations found, return fallback
            if violations:
                return {
                    "is_safe": False,
                    "violations": violations,
                    "safe_response": self._get_fallback_response(context, user_name)
                }
            else:
                return {
                    "is_safe": True,
                    "violations": [],
                    "safe_response": response
                }
                
        except Exception as e:
            logger.error(f"Critical error in check_output_safety: {e}")
            return {
                "is_safe": False,
                "violations": ["output_safety_check_error"],
                "safe_response": self._get_fallback_response(context, user_name)
            }

    def _get_fallback_response(self, context: str, user_name: str) -> str:
        """Get appropriate fallback response based on context"""
        try:
            import random
            fallbacks = self.fallback_responses.get(context, self.fallback_responses["chitchat"])
            selected_fallback = random.choice(fallbacks)
            return selected_fallback.format(user_name=user_name)
        except Exception as e:
            logger.error(f"Error getting fallback response: {e}")
            return f"Halo Pak/Ibu {user_name}! Ada yang bisa saya bantu?"

    def sanitize_response(self, response: str, user_name: str) -> str:
        """Clean and sanitize response"""
        try:
            sanitized = response
            
            # Fix common issues
            sanitized = re.sub(r'\bkamu\b', f'Pak/Ibu {user_name}', sanitized, flags=re.IGNORECASE)
            sanitized = re.sub(r'\bAnda\b', f'Pak/Ibu {user_name}', sanitized, flags=re.IGNORECASE)
            
            # Ensure proper punctuation
            sanitized = sanitized.strip()
            if sanitized and not sanitized.endswith(('.', '!', '?')):
                sanitized += '.'
            
            return sanitized
        except Exception as e:
            logger.error(f"Error sanitizing response: {e}")
            return f"Halo Pak/Ibu {user_name}! Ada yang bisa saya bantu?"
