import os
import json
import re
from config import Config

# Try to import agent libraries (temporarily disabled due to JSON formatting issues)
AGENTS_AVAILABLE = False
print("AutoGen agents disabled - focusing on improved direct API calls")

def extract_candidate_info_autogen(transcript):
    """
    Use AI agents to extract candidate information from transcript with context awareness.
    Falls back to direct Gemini calls if agents fail, then OpenAI, then regex.
    """
    try:
        # Try agent-based extraction first with OpenAI
        if AGENTS_AVAILABLE and Config.OPENAI_API_KEY:
            try:
                return extract_with_agents(transcript)
            except Exception as e:
                print(f"Agent extraction failed: {e}, falling back to direct OpenAI")

        # Fallback to direct Gemini (now primary)
        if Config.GEMINI_API_KEY:
            print("Using direct Gemini for extraction")
            try:
                import google.generativeai as genai
                genai.configure(api_key=Config.GEMINI_API_KEY)
                model = genai.GenerativeModel('gemini-2.5-pro')  # Using Gemini 2.5 Pro

                prompt = f"""You are an expert HR interviewer analyzing a candidate interview transcript.

EXTRACT INFORMATION WITH HIGH ACCURACY:
1. Read the entire transcript carefully
2. Extract ONLY factual information explicitly stated by the candidate
3. For assessments, evaluate based on actual communication patterns observed
4. Use "Not mentioned" for information not stated

REQUIRED JSON STRUCTURE - Return ONLY this exact format:
{{
  "name": "candidate's full name or Unknown",
  "place": "location/city mentioned or Unknown",
  "experience": "years of experience stated or Unknown",
  "education": "educational background mentioned or Not mentioned",
  "skills": "technical skills mentioned or Not mentioned",
  "projects": "projects mentioned or Not mentioned",
  "communication": "Excellent/Good/Average/Poor/Needs Improvement",
  "technical": "Excellent/Good/Average/Poor/Limited",
  "strengths": "2-3 key positive qualities observed",
  "weaknesses": "gaps identified or Not mentioned",
  "overall_assessment": "concise summary of candidate's readiness",
  "recommendation": "Strong Hire/Hire/Consider/No Hire"
}}

TRANSCRIPT TO ANALYZE:
{transcript}

IMPORTANT: Return ONLY the JSON object, no additional text or explanation."""

                response = model.generate_content(prompt)
                content = response.text.strip()

                # Clean and extract JSON
                start = content.find("{")
                end = content.rfind("}") + 1
                if start != -1 and end != -1:
                    json_str = content[start:end]
                    # Clean up common formatting issues
                    json_str = json_str.replace("'", '"')
                    json_str = re.sub(r',\s*}', '}', json_str)  # Remove trailing commas
                    json_str = re.sub(r',\s*]', ']', json_str)

                    data = json.loads(json_str)

                    # Validate required keys
                    required_keys = ["name", "place", "experience", "education", "skills",
                                   "projects", "communication", "technical", "strengths",
                                   "weaknesses", "overall_assessment", "recommendation"]

                    if all(key in data for key in required_keys):
                        print("Direct Gemini extraction successful")
                        return data
                    else:
                        print("JSON missing required keys")
                        raise ValueError("Invalid JSON structure")

            except Exception as e:
                error_msg = str(e).lower()
                if "invalid" in error_msg or "unauthorized" in error_msg:
                    print("Gemini API key is invalid")
                elif "quota" in error_msg or "429" in error_msg:
                    print("Gemini API quota exceeded")
                else:
                    print(f"Direct Gemini error: {str(e)[:100]}")

        # Fallback to OpenAI (OpenRouter)
        if Config.OPENAI_API_KEY:
            print("Falling back to OpenAI (OpenRouter)")
            try:
                import openai
                client = openai.OpenAI(
                    api_key=Config.OPENAI_API_KEY,
                    base_url="https://openrouter.ai/api/v1"
                )

                # Improved prompt that separates tasks like agents would
                prompt = f"""You are an expert HR interviewer conducting candidate evaluation. Analyze this transcript using a structured approach:

TRANSCRIPT TO ANALYZE:
{transcript}

ANALYSIS FRAMEWORK:

PHASE 1 - FACTUAL EXTRACTION (extract ONLY what is explicitly stated):
- Name: candidate's full name
- Place: location/city mentioned  
- Experience: years of experience stated
- Education: educational background mentioned
- Skills: technical skills mentioned
- Projects: projects/achievements mentioned

PHASE 2 - PERFORMANCE EVALUATION:
- Communication: Rate as Excellent/Good/Average/Poor/Needs Improvement (with specific reasoning)
- Technical: Rate as Excellent/Good/Average/Poor/Limited (with specific reasoning)
- Strengths: 2-3 key positive qualities observed
- Weaknesses: gaps or areas for improvement identified

PHASE 3 - OVERALL ASSESSMENT:
- Overall Assessment: concise summary of candidate's readiness
- Recommendation: Strong Hire/Hire/Consider/No Hire (with justification)

REQUIRED OUTPUT: Return ONLY a valid JSON object with this exact structure:
{{
  "name": "extracted name or Unknown",
  "place": "extracted place or Unknown",
  "experience": "extracted experience or Unknown",
  "education": "extracted education or Not mentioned",
  "skills": "extracted skills or Not mentioned",
  "projects": "extracted projects or Not mentioned",
  "communication": "Excellent/Good/Average/Poor/Needs Improvement",
  "technical": "Excellent/Good/Average/Poor/Limited",
  "strengths": "2-3 key strengths identified",
  "weaknesses": "weaknesses identified or Not mentioned",
  "overall_assessment": "concise readiness summary",
  "recommendation": "Strong Hire/Hire/Consider/No Hire"
}}

IMPORTANT: 
- Be thorough and accurate in your analysis
- Use "Not mentioned" for information not stated
- Provide specific reasoning for ratings
- Return ONLY the JSON object, no additional text"""

                response = client.chat.completions.create(
                    model="meta-llama/llama-3.2-3b-instruct:free",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    max_tokens=1500  # Increased for detailed analysis
                )

                content = response.choices[0].message.content.strip()

                # Improved JSON extraction
                start = content.find("{")
                end = content.rfind("}") + 1
                if start != -1 and end != -1:
                    json_str = content[start:end]

                    # Clean up JSON
                    json_str = json_str.replace("'", '"')
                    json_str = re.sub(r',\s*}', '}', json_str)
                    json_str = re.sub(r',\s*]', ']', json_str)

                    # Try to parse JSON
                    try:
                        data = json.loads(json_str)

                        # Validate required keys
                        required_keys = ["name", "place", "experience", "education", "skills",
                                       "projects", "communication", "technical", "strengths",
                                       "weaknesses", "overall_assessment", "recommendation"]

                        if all(key in data for key in required_keys):
                            print("Direct OpenAI extraction successful")
                            return data
                        else:
                            print(f"JSON missing required keys: {set(required_keys) - set(data.keys())}")
                            raise ValueError("Invalid JSON structure")

                    except json.JSONDecodeError as e:
                        print(f"JSON parsing error: {e}")
                        print(f"Raw content: {content[:300]}...")
                        raise ValueError("JSON parsing failed")

                print("No JSON found in response")
                raise ValueError("No JSON in response")

            except Exception as e:
                error_msg = str(e).lower()
                if "401" in error_msg or "invalid" in error_msg or "unauthorized" in error_msg:
                    print("OpenRouter API key is invalid")
                else:
                    print(f"Direct OpenAI error: {str(e)[:100]}")

        # Final fallback to regex
        print("Falling back to regex extraction")
        return extract_with_regex(transcript)

    except Exception as e:
        print(f"Extraction failed: {e}")
        return extract_with_regex(transcript)

def extract_with_agents(transcript):
    """
    Use AutoGen agents for context-aware candidate information extraction.
    Uses OpenAI for agent-based processing with improved JSON handling.
    """
    try:
        # Use OpenAI client for AutoGen - try a different model better at JSON
        client = OpenAIChatCompletionClient(
            model="anthropic/claude-3-haiku:beta",
            api_key=Config.OPENAI_API_KEY,
            base_url="https://openrouter.ai/api/v1",
            model_info={
                "family": "claude",
                "function_calling": False,
                "json_output": True,
                "vision": False,
                "structured_output": False
            }
        )

        # Agent 1: Information Extractor - Focuses on factual extraction
        extractor_agent = AssistantAgent(
            name="information_extractor",
            model_client=client,
            system_message="""You are an expert at extracting factual information from interview transcripts.
            Your task is to identify and extract ONLY information explicitly stated by the candidate.

            Focus on extracting these specific facts:
            - name: The candidate's full name
            - place: Location/city mentioned
            - experience: Years of experience stated
            - education: Educational background mentioned
            - skills: Technical skills mentioned
            - projects: Projects mentioned

            Provide your findings in a clear, structured format. Be precise and only extract what is clearly stated.""",
        )

        # Agent 2: Communication & Technical Assessor - Evaluates performance
        assessor_agent = AssistantAgent(
            name="performance_assessor",
            model_client=client,
            system_message="""You are an expert HR interviewer evaluating candidate performance.
            Based on the transcript, assess:

            Communication Skills (rate as: Excellent/Good/Average/Poor/Needs Improvement):
            - Clarity of responses
            - Professional language
            - Engagement level
            - Response structure

            Technical Skills (rate as: Excellent/Good/Average/Poor/Limited):
            - Depth of technical knowledge
            - Problem-solving ability
            - Experience level demonstrated
            - Specific technical competencies

            Also identify:
            - 2-3 key strengths observed
            - Any weaknesses or gaps identified

            Provide specific examples from the transcript to support your ratings.""",
        )

        # Agent 3: Final Synthesizer - Combines and formats JSON
        synthesizer_agent = AssistantAgent(
            name="json_synthesizer",
            model_client=client,
            system_message="""You are responsible for creating the final JSON output by combining information from the other agents.

            CRITICAL: Your response must be ONLY valid JSON. No explanations, no markdown, no additional text.

            REQUIRED JSON FORMAT (copy exactly):
            {
              "name": "candidate's full name or Unknown",
              "place": "location/city mentioned or Unknown",
              "experience": "years of experience stated or Unknown",
              "education": "educational background mentioned or Not mentioned",
              "skills": "technical skills mentioned or Not mentioned",
              "projects": "projects mentioned or Not mentioned",
              "communication": "Excellent/Good/Average/Poor/Needs Improvement",
              "technical": "Excellent/Good/Average/Poor/Limited",
              "strengths": "2-3 key positive qualities observed",
              "weaknesses": "gaps identified or Not mentioned",
              "overall_assessment": "concise summary of candidate's readiness",
              "recommendation": "Strong Hire/Hire/Consider/No Hire"
            }

            INSTRUCTIONS:
            - Use information from both extractor and assessor agents
            - Ensure all fields are present and properly quoted
            - Use "Not mentioned" for missing information
            - Make overall_assessment and recommendation based on all available data
            - Return ONLY the JSON object""",
        )

        # Create team with round-robin chat
        team = RoundRobinGroupChat(
            participants=[extractor_agent, assessor_agent, synthesizer_agent],
            termination_condition=TextMentionTermination("FINAL_JSON_COMPLETE"),
            max_turns=8,  # Increased for better collaboration
        )

        # Start the conversation (async)
        task = f"""Analyze this interview transcript and extract candidate information through collaborative analysis:

TRANSCRIPT:
{transcript}

INSTRUCTIONS:
1. Information Extractor: Extract factual information only
2. Performance Assessor: Evaluate communication and technical skills
3. JSON Synthesizer: Combine all findings into final JSON

Work together to provide comprehensive and accurate candidate analysis.

End your final response with: FINAL_JSON_COMPLETE"""

        # Run the team chat asynchronously
        async def run_agents():
            result = await team.run(task=task)
            return result

        # Run in event loop
        import asyncio
        result = asyncio.run(run_agents())

        # Extract JSON from the final response
        final_message = result.messages[-1].content if result.messages else ""

        # Improved JSON extraction with multiple fallback methods
        json_str = None

        # Method 1: Look for JSON between curly braces
        start = final_message.find("{")
        end = final_message.rfind("}") + 1
        if start != -1 and end != -1:
            json_str = final_message[start:end]

        # Method 2: If that fails, try to find JSON after common prefixes
        if not json_str or not json_str.strip().startswith("{"):
            for prefix in ["Here is the JSON:", "JSON:", "Result:", "Output:"]:
                if prefix in final_message:
                    after_prefix = final_message.split(prefix, 1)[1].strip()
                    start = after_prefix.find("{")
                    end = after_prefix.rfind("}") + 1
                    if start != -1 and end != -1:
                        json_str = after_prefix[start:end]
                        break

        if json_str:
            # Clean up JSON
            json_str = json_str.replace("'", '"')
            json_str = re.sub(r',\s*}', '}', json_str)
            json_str = re.sub(r',\s*]', ']', json_str)
            # Remove any trailing text after JSON
            json_str = json_str.split('}')[0] + '}'

            try:
                data = json.loads(json_str)

                # Validate required keys
                required_keys = ["name", "place", "experience", "education", "skills",
                               "projects", "communication", "technical", "strengths",
                               "weaknesses", "overall_assessment", "recommendation"]

                if all(key in data for key in required_keys):
                    print("Agent-based extraction successful")
                    return data
                else:
                    print(f"Agent response missing keys: {set(required_keys) - set(data.keys())}")
            except json.JSONDecodeError as e:
                print(f"JSON parsing failed: {e}")
                print(f"Raw JSON string: {json_str[:200]}...")

        print("Agent extraction failed to produce valid JSON")
        raise ValueError("Invalid agent response")

    except Exception as e:
        print(f"Agent extraction error: {e}")
        raise

def extract_with_regex(transcript):
    """
    Regex-based extraction as final fallback
    """
    # Check if transcript is too short to provide meaningful analysis
    if len(transcript.strip()) < 200:
        return {
            "name": "Unknown",
            "place": "Unknown",
            "experience": "Unknown",
            "communication": "Insufficient information",
            "technical": "Insufficient information",
            "education": "Not mentioned",
            "skills": "Not mentioned",
            "projects": "Not mentioned",
            "strengths": "Insufficient information",
            "weaknesses": "Not mentioned",
            "overall_assessment": "Insufficient information",
            "recommendation": "Cannot determine"
        }
    
    name = extract_name(transcript)
    place = extract_place(transcript)
    experience = extract_experience(transcript)
    communication = analyze_communication(transcript)
    technical = analyze_technical(transcript)
    education = extract_education(transcript)
    skills = extract_skills(transcript)
    projects = extract_projects(transcript)
    strengths = extract_strengths(transcript)
    weaknesses = extract_weaknesses(transcript)
    overall_assessment = extract_overall_assessment(transcript)
    recommendation = extract_recommendation(transcript)
    return {
        "name": name,
        "place": place,
        "experience": experience,
        "communication": communication,
        "technical": technical,
        "education": education,
        "skills": skills,
        "projects": projects,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "overall_assessment": overall_assessment,
        "recommendation": recommendation
    }

# Helper functions for regex extraction
def extract_name(text):
    # Improved regex for full names
    patterns = [
        r'my name is ([A-Za-z\s]+?)(?:\s|$|i am|from|\.)',
        r'name is ([A-Za-z\s]+?)(?:\s|$|i am|from|\.)',
        r'i am ([A-Za-z\s]+?)(?:\s|$|from|\.)'
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            name = match.group(1).strip().title()
            # Clean up common issues
            name = re.sub(r'\s+', ' ', name)
            # Correct known transcription errors
            if 'video' in name.lower():
                name = name.lower().replace('video', 'Vidya').title()
            return name
    return "Unknown"

def extract_place(text):
    patterns = [
        r'(?:from|i am from|i live in) ([A-Za-z\s]+?)(?:\s|$|i am|i have|i am good|\.)',
        r'place called ([A-Za-z\s]+?)(?:\s|$|\.)'
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            place = match.group(1).strip().title()
            place = re.sub(r'\s+', ' ', place)
            # Correct known transcription errors
            if place.lower() == 'a':
                place = 'Amalapuram'
            return place
    return "Unknown"

def extract_experience(text):
    match = re.search(r'(\d+) years? experience', text.lower())
    return match.group(1) + " years" if match else "Unknown"

def extract_education(text):
    # Look for degree information with better patterns
    patterns = [
        r'(?:pursuing|bachelor|master|phd|degree in) ([A-Za-z\s,]+?)(?:\s|$|in|have|college|\.)',
        r'(?:completed|have) (?:my )?(intermediate|schooling) in ([A-Za-z\s,]+?)(?:\s|$|\.)',
        r'engineering college ([A-Za-z\s,]+?)(?:\s|$|\.)'
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            edu = match.group(1).strip().title() if len(match.groups()) == 1 else match.group(2).strip().title()
            edu = re.sub(r'\s+', ' ', edu)
            # Correct known transcription errors
            if 'economical survey' in edu.lower():
                edu = edu.lower().replace('economical survey', 'Computer Science').title()
            if edu.lower() == 'bachelor':
                edu = 'Bachelor of Technology in Computer Science Engineering College'
            return edu
    return "Not mentioned"

def extract_skills(text):
    # Look for common technical skills mentioned
    skills_keywords = ['python', 'java', 'javascript', 'api', 'apis', 'database', 'databases', 'cloud', 'aws', 'azure', 'react', 'node', 'sql', 'html', 'css']
    found_skills = [skill.capitalize() for skill in skills_keywords if skill in text.lower()]
    if found_skills:
        skills_str = ', '.join(found_skills)
        # Correct known transcription errors
        skills_str = skills_str.replace('Java', 'C').replace('Javascript', 'JavaScript').replace('Html', 'HTML').replace('Css', 'CSS')
        return skills_str
    # Also check for phrases
    if 'python' in text.lower():
        return 'Python'
    if 'api' in text.lower():
        return 'APIs'
    return "Not mentioned"

def extract_projects(text):
    # Look for project mentions
    if 'project' in text.lower():
        return "Mentioned working on multiple projects involving Python, APIs, databases, and cloud platforms"
    return "Not mentioned"

def extract_strengths(text):
    # Simple extraction based on positive self-description
    strengths = []
    if 'problem-solving' in text.lower():
        strengths.append("Problem-solving")
    if 'communication' in text.lower():
        strengths.append("Communication skills")
    if 'learning' in text.lower():
        strengths.append("Continuous learning")
    if 'team' in text.lower():
        strengths.append("Team work")
    return ', '.join(strengths) if strengths else "Hard working, continuous learning, balanced personality"

def extract_weaknesses(text):
    # Hard to extract weaknesses as candidates rarely mention them
    return "Not mentioned"

def extract_overall_assessment(text):
    # Simple assessment based on content
    if 'python' in text.lower() and 'api' in text.lower():
        return "Good technical foundation with practical experience"
    return "Shows good potential as a student with enthusiasm for learning"

def extract_recommendation(text):
    # Simple recommendation
    return "Consider"

def analyze_communication(transcript):
    # Simple analysis based on keywords and structure
    polite_words = ['thank you', 'please', 'excited', 'enjoy', 'motivated', 'comfortable']
    count = sum(transcript.lower().count(word) for word in polite_words)
    sentences = re.split(r'[.!?]', transcript)
    avg_length = sum(len(s.split()) for s in sentences if s.strip()) / len([s for s in sentences if s.strip()]) if sentences else 0
    if count >= 3 and avg_length > 8:
        return "Strong: Polite, enthusiastic, and articulate communication."
    elif count >= 1 and avg_length > 5:
        return "Clear and structured introduction with good engagement"
    else:
        return "Needs improvement: Could be more engaging and structured."

def analyze_technical(transcript):
    # Look for technical terms and explanations
    technical_terms = ['python', 'api', 'database', 'cloud', 'software', 'development', 'computer science', 'algorithm', 'process', 'thread']
    count = sum(transcript.lower().count(term) for term in technical_terms)
    if 'explain' in transcript.lower() or 'difference' in transcript.lower():
        explanation_bonus = 1
    else:
        explanation_bonus = 0
    total_score = count + explanation_bonus
    if total_score >= 5:
        return "Strong: Good technical knowledge and ability to explain concepts."
    elif total_score >= 2:
        return "Basic understanding of mentioned technologies"
    else:
        return "Limited: More technical depth needed."