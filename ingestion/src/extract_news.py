import os
import json
from typing import List, Optional
from pydantic import BaseModel, Field
from groq import Groq

# 1. Define the Pydantic Schema for Structured JSON Output
class Suspect(BaseModel):
    occupation: Optional[str] = Field(description="Occupation or job of the suspect (e.g., عاطل)")
    criminal_record: Optional[bool] = Field(description="True if the suspect has a prior criminal record (له معلومات جنائية)")
    residence: Optional[str] = Field(description="Residence area of the suspect")
    injuries: Optional[str] = Field(description="Injuries sustained during the incident or escape")

class Victim(BaseModel):
    occupation: Optional[str] = Field(description="Occupation of the victim (e.g., ربة منزل)")
    residence: Optional[str] = Field(description="Residence or police department jurisdiction of the victim")

class StolenItem(BaseModel):
    item_name: str = Field(description="Name/type of the stolen item")
    status: Optional[str] = Field(description="Status of the item (e.g., recovered/عثرت عليه, lost)")

class NewsExtractionSchema(BaseModel):
    incident_type: str = Field(description="Primary category/type of the crime (e.g., سرقة بالإكراه, شروع في سرقة)")
    governorate: Optional[str] = Field(description="Governorate where the incident took place (e.g., الجيزة)")
    police_department: Optional[str] = Field(description="Police department/district (e.g., قسم شرطة أول أكتوبر)")
    social_media_viral: bool = Field(description="Whether the incident was discovered via social media/video tracking")
    weapons_used: List[str] = Field(default_factory=list, description="List of weapons or tools used in the crime")
    stolen_items: List[StolenItem] = Field(default_factory=list, description="List of items stolen and their status")
    suspects: List[Suspect] = Field(default_factory=list, description="Details about the suspect(s)")
    victims: List[Victim] = Field(default_factory=list, description="Details about the victim(s)")
    legal_action_taken: bool = Field(description="True if official legal action was taken (تم إتخاذ الإجراءات القانونية)")
    summary_en: str = Field(description="A brief 2-sentence summary of the incident in English")


# 2. Main Execution Function
# 2. Main Execution Function
def extract_incident_data(news_text: str) -> str:
    # Initialize Groq client (requires GROQ_API_KEY environment variable)
    client = Groq()

    # Pass the JSON schema in system prompt to guarantee structured response
    schema_json = json.dumps(NewsExtractionSchema.model_json_schema(), ensure_ascii=False)
    
    system_prompt = (
        "You are an expert Data Extraction AI specialized in analyzing official Egyptian Ministry of Interior news releases. "
        "Your task is to extract all structured crime details, entity information, stolen property, and geographical markers from the provided Arabic news text. "
        "You MUST respond ONLY with a valid JSON object matching this schema:\n"
        f"{schema_json}"
    )

    # Using llama-3.3-70b-versatile (Active supported model)
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": news_text}
        ],
        response_format={"type": "json_object"},
        temperature=0.1
    )

    return completion.choices[0].message.content
if __name__ == "__main__":
    sample_news = """
    فى إطار كشف ملابسات منشور مدعوم بمقطع فيديو تم تداوله بمواقع التواصل الإجتماعى تضمن تضرر القائم على النشر من أحد الأشخاص لقيامه بتسلق شرفة أحد المنازل لسرقتها وتهديد صاحبة المنزل بإستخدام سلاح أبيض الجيزة. بالفحص تبين عدم ورود بلاغات فى هذا الشأن، وأمكن تحديد مالكة الشقة المشار إليها (ربة منزل – مقيمة بدائرة قسم شرطة أول أكتوبر) وبسؤالها قررت أنه منذ أسبوعين حال عودتها من الخارج إكتشفت تواجد أحد الأشخاص داخل الشقة محل سكنها فى محاولة لسرقتها وقيامه بإشهار سلاح أبيض تجاهها وتهديدها بإلحاق الأذى بها وإستولى على (هاتفها المحمول) ولاذ بالهرب، فقامت بالصياح وطلب الإستغاثة فلاحقه الأهالى وقاموا بتصويره حال عدوه أعلى سور العقار فقام بإلقاء هاتفها بمنور العقار "عثرت عليه" ولاذ بالفرار. أمكن ضبط مرتكب الواقعة (عاطل"له معلومات جنائية" - مقيم بدائرة قسم شرطة ثان أكتوبر)، وبحوزته (السلاح الأبيض "المستخدم فى الواقعة")، وذلك حال شروعه فـى سرقة شقة سكنية أخرى بذات الدائرة ، ولدى محاولتة الهرب عن طريق النزول من منور العقار سقط أرضا وحدثت إصابته بكسر فـى الكاحل، وبمواجهته إعترف بإرتكاب الواقعة على النحو المشار إليه وشروعه فـى سرقة الشقة الأخيرة، وبإستدعاء مالكتها (ربة منزل) إتهمته بالشروع فـى سرقة شقتها. تم إتخاذ الإجراءات القانونية.
    """

    print("Extracting structured data via Groq...\n")
    raw_json = extract_incident_data(sample_news)
    
    # Parse and format the output nicely
    formatted_json = json.dumps(json.loads(raw_json), ensure_ascii=False, indent=2)
    print(formatted_json)