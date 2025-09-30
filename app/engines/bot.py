import os
import logging
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

from .llmguardrails import LLMGuardrails
from app.services.brilargelanguagemodel import BRILargeLanguageModel
from app.prompts.loadyaml import load_prompts

from app.config.config import LLM_CONFIG

# Load env vars
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Bot:
    def __init__(self):
        try:
            self.URL = LLM_CONFIG["url"]
            self.API_KEY = LLM_CONFIG["api_key"]
            if not self.URL or not self.API_KEY:
                raise ValueError("Missing LLAMA_URL or LLAMA_API_KEY")
            
            self.llm_client = BRILargeLanguageModel(
                url=self.URL,
                api_key=self.API_KEY
            )
            self.guardrails = LLMGuardrails()
            self.prompts = load_prompts()

        except Exception as e:
            logger.error(f"Error initializing SmallTalkBot: {e}")
            raise

    async def generate_multiple_responses(
        self,
        user_name: str,
        chat_history: List,
        user_message: str,
        user_state: str ="chitchat",
        user_segment: str ="",
        product_type: str ="",
        product_segment: str ="",
        product_knowledge: Dict =""
    ):
        """Generate 3 different response options with comprehensive guardrails"""
        
        try:

            
            # STEP 1: CHECK INPUT SAFETY
            input_check = self.guardrails.check_input_safety(user_message, user_name)
            if not input_check["is_safe"]:

                logger.warning(f"Unsafe input detected: {input_check['violations']}")
                fallback_response = input_check["message"]
                return [fallback_response] * 3

            # DETECT FIRST MESSAGE
            is_first_message = len(chat_history) == 0
            effective_user_state = "chitchat" if is_first_message else user_state
            
            # SELECT SYSTEM PROMPT
            # try:
            if effective_user_state == "small talk":
                system_prompt = self.prompts["SMALL_TALK_SYSTEM_PROMPT"].format(
                    user_name=user_name,
                    user_segment=user_segment,
                    product_type=product_type,
                    product_segment=product_segment,
                    product_knowledge=product_knowledge
                )
            elif effective_user_state == 'chitchat':
                system_prompt = self.prompts["CHITCHAT_SYSTEM_PROMPT"].format(
                    user_name=user_name,
                    user_segment=user_segment
                )
            else:
                logger.error("system prompt not found, system prompt should small talk or chitchat")
                raise ValueError("system prompt not found, system prompt should small talk or chitchat")

            # BUILD MESSAGES
            messages = [{"role": "system", "content": system_prompt}]

            for turn in chat_history:
                if turn["role"] == "assistant":
                    messages.append({"role": "assistant", "content": turn["content"]})
                elif turn["role"] in ["customer", "user"]:
                    messages.append({"role": "user", "content": turn["content"]})

            # HANDLE USER MESSAGE
            if user_message.strip():
                messages.append({"role": "user", "content": user_message})
            elif is_first_message:
                messages.append({"role": "user", "content": "Halo"})
            else:
                messages.append({"role": "user", "content": "..."})

            # GENERATE RESPONSES
            unique_replies = []
            max_attempts = 6
            attempt_count = 0
            
            while len(unique_replies) < 3 and attempt_count < max_attempts:
                try:
                    sampling_params = {
                        "temperature": min(0.8, 0.6 + (attempt_count * 0.05)),
                        "top_p": 0.85,
                        "max_tokens": 150
                    }
                    
                    response = await self.llm_client.async_create_response(
                        messages=messages,
                        sampling_params=sampling_params
                    )
                    raw_reply = response.get("llm_answer", "").strip()
                    
                    if raw_reply:
                        # CHECK OUTPUT SAFETY
                        output_check = self.guardrails.check_output_safety(
                            raw_reply, user_name, effective_user_state
                        )
                        
                        if not output_check["is_safe"]:
                            safe_reply = output_check["safe_response"]
                        else:
                            safe_reply = output_check["safe_response"]
                        
                        # SANITIZE RESPONSE
                        final_reply = self.guardrails.sanitize_response(safe_reply, user_name)
                        
                        if final_reply and final_reply not in unique_replies:
                            unique_replies.append(final_reply)
                            
                except Exception as e:
                    logger.error(f"Error generating response {attempt_count + 1}: {str(e)}", exc_info=True)
                    fallback = self.guardrails._get_fallback_response(effective_user_state, user_name)
                    if fallback not in unique_replies:
                        unique_replies.append(fallback)
                
                attempt_count += 1

            # ENSURE WE HAVE 3 RESPONSES
            if len(unique_replies) == 0:
                context = "greeting" if is_first_message else effective_user_state
                unique_replies = [
                    self.guardrails._get_fallback_response(context, user_name)
                    for _ in range(3)
                ]
            
            # PAD WITH VARIATIONS
            while len(unique_replies) < 3:
                base = unique_replies[0]
                variation = self._create_variation(base, user_name)
                if variation not in unique_replies:
                    unique_replies.append(variation)
                else:
                    context = "greeting" if is_first_message else effective_user_state
                    fallback = self.guardrails._get_fallback_response(context, user_name)
                    unique_replies.append(fallback)
            
            return unique_replies[:3]
            
        except Exception as e:
            logger.error(f"Critical error in generate_multiple_responses: {str(e)}")
            raise

    def _create_variation(self, base_response: str, user_name: str) -> str:
        """Create simple variation of response"""
        try:
            variations = [
                base_response.replace("Halo", "Hai"),
                base_response.replace("Apa kabar", "Gimana kabar"),
                base_response.replace("hari ini", "sekarang"),
                base_response.replace("!", "."),
            ]
            
            for var in variations:
                if var != base_response:
                    return var
            
            return f"Pak/Ibu {user_name}, senang bisa ngobrol dengan Anda!"
        except Exception as e:
            logger.error(f"Error creating variation: {e}")
            return f"Halo Pak/Ibu {user_name}! Ada yang bisa saya bantu?"
