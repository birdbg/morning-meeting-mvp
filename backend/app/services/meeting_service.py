from app.services.data_service import load_mock_data
from app.core.llm import call_llm
import json
from datetime import datetime
MEETING_STORE = {}

def _local_generate(data: dict) -> dict:
    production, equipment, quality, energy, safety = data['production'], data['equipment'], data['quality'], data['energy'], data['safety']
    summary = f"{data['date']}制造管控中心整体运行基本平稳，生产完成率{production['completion_rate']}。设备方面发生{equipment['abnormal_count']}项异常，主要集中在{equipment['main_issue']}。质量合格率{quality['pass_rate']}，能源单耗{energy['unit_consumption']}，安全事故为{safety['incidents']}起。"
    slides = [
        {'page_no':1,'title':'今日早会总览','content':f"生产完成率：{production['completion_rate']}\n设备异常：{equipment['abnormal_count']}项\n质量合格率：{quality['pass_rate']}\n安全事故：{safety['incidents']}起",'script':f"各位领导、同事，下面开始今日制造管控中心智能早会播报。昨日整体运行基本平稳，生产完成率为{production['completion_rate']}，质量合格率为{quality['pass_rate']}，安全事故为{safety['incidents']}起。"},
        {'page_no':2,'title':'生产运行情况','content':f"计划产量：{production['plan']}吨\n实际产量：{production['actual']}吨\n完成率：{production['completion_rate']}\nA产线：{production['line_a']}\nB产线：{production['line_b']}",'script':f"生产方面，计划产量{production['plan']}吨，实际完成{production['actual']}吨，完成率{production['completion_rate']}。A产线运行平稳，B产线受设备短停影响，节奏有所波动。"},
        {'page_no':3,'title':'设备状态与异常','content':f"设备异常：{equipment['abnormal_count']}项\n主要问题：{equipment['main_issue']}\n停机时长：{equipment['downtime_minutes']}分钟\n风险等级：{equipment['risk_level']}",'script':f"设备方面，共发生{equipment['abnormal_count']}项异常，主要问题为{equipment['main_issue']}，累计停机{equipment['downtime_minutes']}分钟，风险等级为{equipment['risk_level']}。"},
        {'page_no':4,'title':'质量情况','content':f"质量合格率：{quality['pass_rate']}\n缺陷数量：{quality['defects']}项\n主要缺陷：{quality['main_defect']}\n趋势：{quality['trend']}",'script':f"质量方面，合格率为{quality['pass_rate']}，缺陷数量{quality['defects']}项，主要为{quality['main_defect']}，较昨日{quality['trend']}，需要持续关注。"},
        {'page_no':5,'title':'能源消耗情况','content':f"电耗：{energy['electricity']}\n煤气：{energy['gas']}\n单耗：{energy['unit_consumption']}\n最大需量：{energy['peak_demand']}",'script':f"能源方面，昨日电耗{energy['electricity']}，煤气消耗{energy['gas']}，单耗{energy['unit_consumption']}，最大需量{energy['peak_demand']}，建议加强峰值用能管控。"},
        {'page_no':6,'title':'今日重点关注','content':f"1. 关注B产线设备稳定性\n2. 跟踪表面划伤缺陷\n3. 控制最大需量峰值\n4. 加强{safety['focus']}",'script':f"今日重点关注四项工作：第一，关注B产线设备稳定性；第二，跟踪表面划伤缺陷；第三，控制最大需量峰值；第四，加强{safety['focus']}。"},
    ]
    return {'summary': summary, 'slides': slides}

def generate_meeting() -> dict:
    data = load_mock_data()
    prompt = '请根据以下制造管控中心早会数据，生成早会摘要和6页早会内容。要求：输出JSON，字段包括 summary 和 slides；slides每项包括 page_no、title、content、script；script要适合语音播报；不要编造输入之外的数据。数据：' + json.dumps(data, ensure_ascii=False)
    llm_text = call_llm(prompt)
    result = None
    if llm_text:
        try:
            clean = llm_text.strip().replace('```json','').replace('```','')
            result = json.loads(clean)
        except Exception:
            result = None
    if not result:
        result = _local_generate(data)
    meeting_id = len(MEETING_STORE) + 1
    meeting = {'id': meeting_id, 'title': f"{data['plant']}智能早会", 'date': data['date'], 'created_at': datetime.now().isoformat(timespec='seconds'), 'summary': result['summary'], 'slides': result['slides'], 'ppt_url': None, 'audio_url': None}
    MEETING_STORE[meeting_id] = meeting
    return meeting

def get_meeting(meeting_id: int): return MEETING_STORE.get(meeting_id)
def list_meetings(): return list(MEETING_STORE.values())
def update_meeting_file(meeting_id: int, field: str, value: str):
    if meeting_id in MEETING_STORE: MEETING_STORE[meeting_id][field] = value
    return MEETING_STORE.get(meeting_id)
