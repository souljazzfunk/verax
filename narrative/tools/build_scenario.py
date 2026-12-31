"""Build the engine scenario JSON (schemas/data_format.md v0.3) from the writer YAML.
Text lives in narrative/scenes/*.yaml (by line id). Structure lives here.
Usage: python3 -I narrative/tools/build_scenario.py  ->  narrative/build/scenario.json
"""
import json, os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lines import collect
from mission_board import BOARD as MISSION_BOARD  # engine thread: Hawaii board data

L = collect()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'scenario.json')

def T(ja, en): return {'ja': ja, 'en': en}

SPEAKER = {
    'narr': None, 'narr_clock': None, 'narr_newsreel': 'record', 'ed': 'ed_inner',
    'CH-01': 'ed', 'CH-02': 'greenwald', 'CH-03': 'poitras', 'CH-04': 'macaskill', 'CH-05': 'gellman',
    'CH-06': 'lindsay', 'CH-07': 'tibbo', 'CH-09': 'ho', 'CH-14': 'harrison', 'CH-17': 'kucherena',
    'FX-01': 'front_desk', 'FX-04': 'suits', 'FX-05': 'kay', 'FX-06': 'maricel', 'FX-07': 'ravin',
    'FX-07_dilini': 'dilini', 'FX-08': 'saman', 'FX-09': 'wong',
    'tv_wyden': 'tv_wyden', 'tv_clapper': 'tv_clapper', 'tv_news': 'tv_news', 'tv_putin': 'tv_putin', 'tv_obama': 'tv_obama',
    'supervisor': 'supervisor', 'neighbor': 'neighbor',
}
CHARS = {
    'tv_obama': T('TV：オバマ', 'TV: Obama'),
    'tv_putin': T('TV：プーチン', 'TV: Putin'),
    'tv_news': T('TV：キャスター', 'TV: Anchor'),
    'tv_clapper': T('TV：クラッパー', 'TV: Clapper'),
    'tv_wyden': T('TV：ワイデン', 'TV: Wyden'),
    'ed': T('エド', 'Ed'), 'ed_inner': T('（エド）', '(Ed)'), 'record': T('記録', 'Record'), 'tv': T('テレビ', 'TV'),
    'greenwald': T('グリーンウォルド', 'Greenwald'), 'poitras': T('ポイトラス', 'Poitras'), 'macaskill': T('マカスキル', 'MacAskill'),
    'gellman': T('ゲルマン', 'Gellman'), 'lindsay': T('リンゼイ', 'Lindsay'), 'tibbo': T('ティボ', 'Tibbo'),
    'ho': T('ホー議員', 'Albert Ho'), 'harrison': T('ハリソン', 'Harrison'), 'kucherena': T('クチェレナ', 'Kucherena'),
    'front_desk': T('フロント', 'Front desk'), 'suits': T('スーツの男', 'Man in a suit'), 'kay': T('ケイ', 'Kay'),
    'maricel': T('マリセル', 'Maricel'), 'ravin': T('ラヴィン', 'Ravin'), 'dilini': T('ディルニ', 'Dilini'),
    'saman': T('サマン', 'Saman'), 'wong': T('ウォン弁護士', 'Mr. Wong'), 'supervisor': T('上司', 'Supervisor'),
    'neighbor': T('隣人', 'Neighbor'),
}

def S(*ids):
    """say actions for line ids"""
    acts = []
    for i in ids:
        ln = L[i]
        a = {'say': T(ln['ja'], ln['en'])}
        sp = SPEAKER.get(ln['speaker'], 'MISSING')
        if sp == 'MISSING': raise SystemExit(f'unknown speaker {ln["speaker"]} in {i}')
        if sp: a['speaker'] = sp
        acts.append(a)
    return acts

def say(ja, en, sp=None):
    a = {'say': T(ja, en)}
    if sp: a['speaker'] = sp
    return a

# ---------- evidence & inferences ----------
EV = {  # id -> (ja, en, confidence)
 'EV_CLAPPER_TESTIMONY': ('3/12 クラッパー長官は議会で「いいえ」「故意には」と答弁した', 'On 3/12 Clapper told Congress "No, sir" and "Not wittingly"', 'confirmed'),
 'EV_HEARTBEAT_LOGS': ('自分が作った集約システムには、閲覧のすべてが記録される', 'The aggregation system I built logs every read', 'claim'),
 'EV_PRISM_SLIDES': ('PRISMのスライドに、大手各社の収集開始日。対象にはメールやチャットも含まれる', 'PRISM slides list collection dates by company. Material includes email and chats', 'confirmed'),
 'EV_XKS_TRAINING': ('訓練画面ではメールアドレスや接続元のIPアドレスから、メールや閲覧履歴を検索できた', 'The training screen lets me search mail and browsing history by email or source IP address', 'confirmed'),
 'EV_FIVE_EYES_DOC': ('英・加・豪・NZは生の傍受データをNSAと共有している', 'UK, Canada, Australia and NZ share raw intercepts with the NSA', 'confirmed'),
 'EV_DRAKE_FILE': ('内部の手続きを踏んだドレイクは、家宅捜索と起訴を受けた', 'Drake went through channels and got a raid and an indictment', 'confirmed'),
 'EV_CINCINNATUS_THREAD': ('グリーンウォルドは、暗号化の設定をしてくれない', 'Greenwald still has not set up encryption', 'confirmed'),
 'EV_GPG_VIDEO': ('1/6 に暗号化の解説動画を送ったが、反応がない', 'Sent an encryption how-to video on 1/6. No response', 'claim'),
 'EV_POITRAS_BINNEY_ARTICLE': ('ポイトラスは監視の被害者であり、身を守る術を知っている', 'Poitras has been watched and knows how to protect herself', 'confirmed'),
 'EV_POST_72H_REFUSAL': ('ワシントン・ポストは72時間以内の掲載を約束しなかった', 'The Post would not promise publication within 72 hours', 'confirmed'),
 'EV_HK_EXTRADITION_LAW': ('香港は米国と引渡しの取り決めがあるが、審理は香港の裁判所が行う', 'HK has a surrender deal with the US, but its own courts hear each case', 'confirmed'),
 'EV_EPILEPSY_RECORD': ('てんかんの診断は本物。治療のための休職は確かめられても崩れない', 'The epilepsy diagnosis is real. Medical leave holds up if checked', 'confirmed'),
 'EV_LINDSAY_NOTE': ('リンゼイに残すメモ。書いたことは、すべて彼女が問われる', 'The note for Lindsay. Whatever it says, she will be asked about it', 'claim'),
 'EV_ALLIGATOR_PROTOCOL': ('合図：ワニの置物の前、10:00、不成立なら10:20。手に揃っていないキューブ。問「レストランは何時に開く？」答「正午だよ。でも、やめておいたほうがいい。料理がまずいから」', 'Protocol: by the alligator, 10:00, fallback 10:20, scrambled cube in hand. Q: "What time does the restaurant open?" A: "At noon. But don\'t go there. The food is bad."', 'confirmed'),
 'EV_RUBIKS_CUBE': ('揃っていないルービックキューブ。目印', 'A scrambled Rubik\'s Cube. The signal', 'confirmed'),
 'EV_MINIBAR': ('記者たちは携帯電話を持って部屋に来る', 'The journalists arrive with phones in their pockets', 'confirmed'),
 'EV_RED_HOOD': ('机の真上に煙感知器。天井の隅は見えない', 'A smoke detector right above the desk. The ceiling corner is dark', 'claim'),
 'EV_FIRE_ALARM': ('火災報知器が鳴り、止まり、また鳴った。煙はない', 'The alarm rang, stopped, rang again. No smoke', 'confirmed'),
 'EV_HEADLINES': ('6/5〜6/8\u3000監視計画が一面に。情報源の名前は出ていない', 'June 5–8. The surveillance programs make the front pages. The source is unnamed', 'confirmed'),
 'EV_COLLEAGUE_SUSPICION': ('NSAで内部の犯人探しが始まり、クニアの同僚が疑われている', 'An internal leak hunt has begun; Kunia colleagues are suspected', 'claim'),
 'EV_NSA_POLICE_VISIT': ('ハワイの家に捜査員が来て、リンゼイが事情を聴かれている', 'Investigators came to the house; Lindsay is being questioned', 'claim'),
 'EV_VIDEO_BACKGROUND': ('動画の背景のランプと家具から、ホテルを特定できる', 'The lamp and furniture in the video can identify the hotel', 'confirmed'),
 'EV_PRESS_SWARM': ('6/10 朝、ホテルの前に中継車が集まった', 'By the morning of 6/10, broadcast vans are outside the hotel', 'confirmed'),
 'EV_TIBBO_ADVICE': ('香港で戦えば、保釈なしで何年も拘置されうる', 'Fighting in HK could mean years in detention without bail', 'claim'),
 'EV_HELPERS_STATUS': ('匿ってくれる家族は庇護申請中。警察が来れば申請が危うい', 'The hosts are asylum seekers; one police visit could end their claim', 'confirmed'),
 'EV_SPY_NARRATIVE': ('米国の評論家：香港にいるなら北京のために働いているはずだ', 'US pundits: if he is in Hong Kong, he must work for Beijing', 'confirmed'),
 'EV_PROVISIONAL_ARREST': ('米国が香港に仮拘束を要請。香港は「説明」を求めた', 'The US asked HK to detain me; HK asked for clarification', 'confirmed'),
 'EV_UK_AIRLINE_ALERT': ('英国は航空会社に、彼を英国へ運ばないよう通知した', 'Britain told airlines not to fly him to the UK', 'confirmed'),
 'EV_JAMES_ERROR': ('要請書のミドルネームは「ジェームズ」。旅券番号もない', 'The request says "James" and has no passport number', 'confirmed'),
 'EV_INTERMEDIARY_MESSAGE': ('「政府は出国を止めない」という伝言。出所は不明', '"The government won\'t stop you leaving." Source unclear', 'rumor'),
 'EV_LAISSEZ_PASSER': ('エクアドルの渡航証。旅券ではないが、もう一枚の紙', 'An Ecuadorian safe-conduct: not a passport, but a second paper', 'confirmed'),
 'EV_HARRISON_ROUTE': ('ハリソンの旅程案。香港からモスクワへ、その先はハバナ経由でキトを目指す', 'Harrison’s proposed itinerary runs from Hong Kong to Moscow, then via Havana toward Quito', 'confirmed'),
 'EV_PASSPORT_WARNING': ('起訴が公になれば、旅券はいつでも取り消されうる', 'Once charges are public, the passport can be cancelled any hour', 'claim'),
 'EV_PASSPORT_REVOKED': ('モスクワの乗り継ぎで、旅券が使えなかった', 'In Moscow the passport no longer works', 'confirmed'),
 'EV_LOUNGE_OFFER': ('スーツの男たち：「助けてくれる友人がいなければ」', 'Men in suits: "without friends who can help"', 'claim'),
 'EV_HAVANA_SEAT': ('ハバナ行きSU150便、17A席は空席のまま飛んだ', 'SU150 to Havana flew with seat 17A empty', 'confirmed'),
 'EV_TRANSIT_ZONE': ('入国もできず、出国もできず、どの便にも乗れない', 'No entering Russia, no leaving the airport, no boarding anything', 'confirmed'),
 'EV_SAFE_CONDUCT_VOID': ('6/30 エクアドルが渡航証を無効と発表', '6/30 Ecuador declares the safe-conduct invalid', 'confirmed'),
 'EV_PUTIN_CONDITION': ('プーチン：「米国に損害を与えることを目的とした活動」をやめること', 'Putin: stop "his work aimed at inflicting damage on our American partners"', 'confirmed'),
 'EV_ASYLUM_REPLIES': ('21か国へ申請。多くは「領土内でなければ申請できない」', '21 applications; most say "only on our territory"', 'confirmed'),
 'EV_MORALES_NEWS': ('7/2 モラレス大統領機が領空通過を拒まれ、ウィーンに着陸', '7/2 Morales\'s jet was denied airspace and landed in Vienna', 'confirmed'),
 'EV_ROUTE_MAP': ('モスクワから中南米への線は、どれも同盟国の空を横切る', 'Every line from Moscow to Latin America crosses an ally\'s sky', 'confirmed'),
 'EV_BULK_PHONE_RECORDS': ('秘密の裁判所の命令で、電話会社は全通話の記録を毎日差し出している（215条）', 'Under a secret court order, phone companies hand over every call record daily (Section 215)', 'confirmed'),
 'EV_LOVEINT': ('検索画面で恋人や元配偶者を調べた分析官がいた（LOVEINT）', 'Analysts used the search screen on lovers and exes (LOVEINT)', 'confirmed'),
 'EV_BOUNDLESS_INFORMANT': ('局内の集計では、この30日で約970億件。米国内からも数十億件', "The agency's own tally: about 97 billion records in 30 days, billions from inside the US", 'confirmed'),
 'EV_KEY_FINGERPRINT': ('仲介者が別経路で送った、ポイトラスの鍵の指紋（40文字）', "The 40-character fingerprint of Poitras's key, sent by the intermediary through a separate channel", 'confirmed'),
 'EV_LEAVE_ACCESS_REVIEW': ('【ゲーム上のルール】休職中は閲覧が止まり、復帰時に記録が見直される', '[Game rule] On leave, access is suspended and reviewed on return', 'claim'),
 'EV_LEAK_HUNT_SPEED': ('5/13 司法省がAP記者の通話記録を押さえていた。記事が出れば、閲覧記録から数日で絞られる', '5/13: DOJ seized AP reporters\' phone records. Once a story runs, the logs narrow it down in days', 'confirmed'),
 'EV_POST_PRACTICE': ('大手紙は政府に事前に知らせ、求めに応じて記事を止めることがある', 'Big papers warn the government and sometimes hold stories on request', 'confirmed'),
 'EV_ICELAND_JET': ('アイスランド：ジェットは用意できるが、申請は国内でしか受け付けない', 'Iceland: a jet is offered, but asylum only on Icelandic soil', 'claim'),
 'EV_CARRY_RISK': ('国境ごとに持ち物は写し取られうる。持っていれば「売った」と言われる', 'What I carry can be imaged at every border, and called a sale', 'claim'),
 'EV_CABLEGATE_LESSON': ('2011年、米外交公電が無修正で全面公開され、名前の出た情報提供者が危険にさらされた', '2011: the US diplomatic cables leaked unredacted, exposing named informants', 'confirmed'),
 'EV_PHONE_MIC': ('新聞記事（2006年）｜FBIが携帯のマイクを遠隔で起動し、周囲の会話を録音', "Newspaper, 2006: the FBI remotely switched on a suspect's phone microphone to record nearby talk, with a judge's approval", 'confirmed'),
 'EV_FOUR_TO_SIX_WEEKS': ('ポイトラスに「4〜6週間」と伝えた。「行き先は一週間前に。航空券を取るから」', "Told Poitras 'four to six weeks'. 'Tell me where a week ahead. We need to book flights.'", 'confirmed'),
 'EV_HOLDER_LETTER': ('ホルダー書簡：死刑なし、拷問なし、米国への片道旅券', 'Holder letter: no death penalty, no torture, one-way passport home', 'confirmed'),
}
INF = {  # id -> (ja, en, all_of, any_of)
 'R_LIE': ('長官の答弁は、自分が毎日見ているものと矛盾する', 'The testimony contradicts what I see every day', ['EV_CLAPPER_TESTIMONY', 'EV_BULK_PHONE_RECORDS'], []),
 'I_INTERNAL_FUTILE': ('手続きを守っても、訴えた本人が捜査の対象になりうる', 'Even following procedure can leave the whistleblower under investigation', ['EV_DRAKE_FILE'], []),
 'I_POITRAS_SAFE': ('監視されてきたポイトラスは、すでに身を守る術を持っている', 'Poitras, long watched, already protects herself', ['EV_POITRAS_BINNEY_ARTICLE'], ['EV_CINCINNATUS_THREAD', 'EV_GPG_VIDEO', 'EV_POST_72H_REFUSAL']),
 'I_NETWORK_IS_EVIDENCE': ('自宅の回線なら、接続元から僕にたどり着ける', 'A connection from home could lead back to me', ['EV_XKS_TRAINING', 'EV_HEARTBEAT_LOGS'], []),
 'I_IGNORANCE_PROTECTS': ('計画は話さない。聞かれても、彼女は本当に知らないと言える', 'Keep the plan to myself so she can truthfully say she didn’t know', ['EV_LINDSAY_NOTE'], []),
 'I_HK_BUYS_TIME': ('香港。引き渡しの前に現地の裁判所で争える', 'Hong Kong. I can contest extradition in a local court', ['EV_HK_EXTRADITION_LAW', 'EV_FIVE_EYES_DOC'], []),
 'I_TRUE_COVER': ('嘘は調べられる。本当の理由なら崩れない', 'A lie can be checked; a true reason holds', ['EV_EPILEPSY_RECORD'], []),
 'I_PHONES_ARE_MICS': ('携帯は、持ち主の知らないうちにマイクになる', 'A phone can be a microphone its owner doesn\'t control', ['EV_MINIBAR', 'EV_PHONE_MIC'], []),
 'I_CRYPTO_REQUIRED': ('平文なら、傍受されたときに本文まで読まれる', 'If intercepted, a plaintext message exposes its contents', ['EV_PRISM_SLIDES'], ['EV_CINCINNATUS_THREAD', 'EV_XKS_TRAINING']),
 'I_LET_JOURNALISTS_JUDGE': ('何を報じるかを自分で決めれば、守るべき人まで晒す。判断は記者に', 'Decide alone what goes public and the innocent get exposed: let journalists judge', ['EV_CABLEGATE_LESSON'], ['EV_POITRAS_BINNEY_ARTICLE']),
 'I_ROOM_IS_WATCHED': ('天井の死角から、手元を撮られる可能性がある', 'A camera out of sight overhead could record my hands', ['EV_RED_HOOD'], []),
 'I_VERIFY_BEFORE_REACTING': ('恐怖で動けば、自分で自分を見つけさせる', 'Panic would do their finding for them', ['EV_FIRE_ALARM'], []),
 'I_REVEAL_ON_OWN_TERMS': ('同僚たちだ。僕から名乗れば、彼らへの疑いを晴らせる', 'My colleagues. Coming forward could clear their names', ['EV_HEADLINES', 'EV_COLLEAGUE_SUSPICION'], []),
 'I_HOTEL_BURNED': ('顔が出た以上、このホテルは罠だ', 'With my face public, this hotel is a trap', [], ['EV_VIDEO_BACKGROUND', 'EV_PRESS_SWARM']),
 'I_HOSTS_AT_RISK': ('僕の居場所が割れれば、家族の庇護申請まで危うくなる', 'If I’m found here, the family’s asylum claim could be at risk', ['EV_HELPERS_STATUS'], []),
 'I_EXIT_WINDOW': ('何年も拘置されかねない。出られるうちに出よう', 'I could spend years in custody. Leave while I still can', ['EV_TIBBO_ADVICE'], ['EV_PROVISIONAL_ARREST', 'EV_INTERMEDIARY_MESSAGE', 'EV_HK_EXTRADITION_LAW']),
 'I_NO_LEVERAGE': ('持たずに出る。国境で資料をコピーされる危険をなくせる', 'Leave the files behind so they cannot be copied at the border', ['EV_SPY_NARRATIVE', 'EV_CARRY_RISK'], []),
 'I_VERIFY_THEN_SEND': ('返事が来ても本人とは限らない。鍵を別の経路で照合してから送る', 'A reply is not proof; verify the key by a second channel first', ['EV_KEY_FINGERPRINT'], []),
 'I_CARRY_BEFORE_LEAVE': ('持ち出しを終えてから。休職中は閲覧できず、復帰時に記録を調べられる', 'Finish first. Access stops during leave and the logs are reviewed on return', ['EV_HEARTBEAT_LOGS', 'EV_LEAVE_ACCESS_REVIEW'], []),
 'I_PUBLISH_AFTER_EXIT': ('記事が出れば、数日で閲覧記録から絞り込まれる。出るのは国を出てから', 'Once a story runs, the logs point to me within days: it runs after I am gone', ['EV_LEAK_HUNT_SPEED'], ['EV_DRAKE_FILE', 'EV_HEARTBEAT_LOGS']),
 'I_WHERE_FIRST': ('記者が航空券を取れるよう、合流の日程を詰める前に行き先を決める', "Pick the destination before fixing meeting dates so the reporters can book flights", ['EV_FOUR_TO_SIX_WEEKS'], []),
 'I_HUNT_BEGINS': ('閲覧記録をさかのぼって、内部の犯人探しを始める', 'Go back through the access logs to find the insider', ['EV_HEADLINES', 'EV_HEARTBEAT_LOGS'], []),
 'I_PLAN_HOLDS': ('記事は段取りどおりに出ている。まだ名前は出ていない', 'The stories are running to plan; my name is not out yet', ['EV_HEADLINES'], []),
 'I_PUBLISH_ON_TIME': ('ポスト一紙に任せたら、期限までに記事が出る保証はない', 'If I rely on the Post alone, I cannot count on publication by the deadline', ['EV_POST_72H_REFUSAL'], ['EV_POST_PRACTICE']),
 'I_PAPERLESS': ('乗らない。もう一度旅券を出しても、有効な書類として通らない', 'Stay here. Presenting the same rejected passport again won’t get me through', ['EV_PASSPORT_REVOKED'], ['EV_PASSPORT_WARNING', 'EV_TRANSIT_ZONE']),
 'I_NO_FAIR_TRIAL': ('死刑と拷問には触れている。公益のためだったと弁明できる保証はない', 'It addresses execution and torture. It gives no guarantee of a public-interest defence', ['EV_HOLDER_LETTER'], []),
 'I_SECOND_DOCUMENT': ('旅券は空の上で消えうる。二枚目の書類が要る', 'A passport can vanish mid-air; a second document is needed', ['EV_LAISSEZ_PASSER', 'EV_PASSPORT_WARNING'], []),
 'I_AIRSPACE': ('モスクワへ。そこからハバナ経由で中南米を目指せる', 'Moscow. From there I can try to reach Latin America via Havana', ['EV_FIVE_EYES_DOC', 'EV_HARRISON_ROUTE'], []),
 'I_TRANSIT_TRAP': ('大統領機でも領空通過を拒まれる。ここで庇護を求めよう', 'Even a presidential plane can be denied overflight. Seek asylum here', ['EV_TRANSIT_ZONE', 'EV_ASYLUM_REPLIES', 'EV_MORALES_NEWS'], []),
}
def evf(e): return 'ev_' + e[3:].lower()
def inf_flag(i): return 'inf_' + i.lower()

def EVG(*ids):
    acts = []
    for e in ids:
        ja, en, conf = EV[e]
        acts.append({'if': '!' + evf(e), 'then': [{'set': {evf(e): True}}, {'note': {'id': e, 'text': T(ja, en), 'kind': 'fact', 'confidence': conf}}]})
    return acts

def inf_cond(i):
    _, _, a, b = INF[i]
    c = [evf(e) for e in a]
    if b: c.append({'any': [evf(e) for e in b]})
    return c

# Deductions are questions with a conclusion pick and a grounds pick (05 Game Designer, GD-DEDUCE-001).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'mechanics'))
from deduction_builder import Deductions
# Questions written by 03 for 05 to adopt into deductions.yaml (same format).
DED_PENDING = {'I_LET_JOURNALISTS_JUDGE': {'id': 'I_LET_JOURNALISTS_JUDGE',
  'question': T('渡した資料の、何を世に出すか。誰が決める？', 'Of what is handed over, what goes public? Who decides?'),
  'conclusions': [
    {'text': T('自分で決めて、全部ネットに出す。隠すほうが不誠実だ', 'I’ll decide and put it all online. Holding back is dishonest'), 'mis': 'mis_dump_ok', 'echo': {'gate': 'G1c_SELECTION', 'option': 'H1c_PUBLISH_MYSELF'}},
    {'text': T('自分だけで決めれば、守るべき人まで晒す。判断は記者に任せる', 'If I decide alone, I could expose people who need protecting. Let the journalists judge'), 'correct': True},
    {'text': T('読めたものは全部渡す。多いほど証拠になる', 'Hand over everything I could read. More is more proof'), 'mis': 'mis_more_is_proof', 'echo': {'gate': 'G1c_SELECTION', 'option': 'H1c_ALL'}}],
  'grounds': {'accept': ['EV_CABLEGATE_LESSON'], 'distractors': ['EV_PRISM_SLIDES', 'EV_DRAKE_FILE']}}}
DED = None  # built once say() and the tables exist; see think_target
def think_target(i, extra_lines=(), label=None):
    global DED
    if DED is None: DED = Deductions(T, say, EV, inf_cond, inf_flag, evf)
    if i not in DED.spec and i in DED_PENDING: DED.spec[i] = DED_PENDING[i]
    if i not in DED.spec:  # simple one-step deduction until 05 adds a question for it
        ja, en, _, _ = INF[i]
        return {'id': i.lower(), 'label': label or T('推理：' + ja, 'Deduce: ' + en), 'if': {'all': inf_cond(i) + ['!' + inf_flag(i)]},
                'actions': S(*extra_lines) + [{'set': {inf_flag(i): True}}, {'note': {'id': i, 'text': T(ja, en), 'kind': 'guess'}}, {'sfx': 'crypto_ok'}]}
    return DED.think_target(i, S(*extra_lines))
def E(gate):
    """Ed's inner voice repeats a wrong idea right before the gate it would mislead."""
    global DED
    if DED is None: DED = Deductions(T, say, EV, inf_cond, inf_flag, evf)
    return DED.gate_echo(gate)

def tgt(id, ja, en, actions, aliases=None, **kw):
    # Allow backing out before a single click commits a dangerous action.
    if any(a.get('goto', '').startswith('fa_') or 'host_exposure' in a.get('inc', {}) for a in actions):
        actions = [{'prompt': T(ja + '？', en + '?'), 'choice': [
            {'label': T('思いとどまる', 'Reconsider'), 'actions': []},
            {'label': T(ja, en), 'actions': actions}]}]
    t = {'id': id, 'label': T(ja, en), 'actions': actions}
    if aliases: t['aliases'] = aliases
    t.update(kw)
    return t

# Risk model (Laiken 2026-12-16): a missed or wrong precaution raises Heat at once (and the trace tally used by
# the true ending); a real, documented precaution lowers it. A risky choice may leave a hindsight line from Ed at
# the next scene. The lines are hedged ("may have"), because history can't confirm what a different choice would have done.
def trace(n, ja, en, hs=None):
    a = {'inc': {'trace': n}, 'heat': n, 'cause': T(ja, en)}
    if hs: a['set'] = {'hs_' + hs: True}
    return a
def safe(n, ja, en): return {'heat': -n, 'reason': T(ja, en)}
def pursuit(n, ja, en): return {'heat': n, 'reason': T(ja, en)}
HS = ['search', 'timing', 'early', 'never', 'leave', 'opsec', 'key', 'spot', 'tell', 'drip', 'ticket', 'outside', 'door', 'sign', 'linger', 'rv', 'phones', 'typed', 'corridor', 'post', 'lobby', 'bags', 'stay', 'left', 'counter']
def hindsight():
    return [{'if': 'hs_' + k, 'then': [
        {'settleHeat': k, **S('HS-' + k)[0]}, {'set': {'hs_' + k: False}}]} for k in HS]

# ---------- clock ----------
def utc(s): return datetime.fromisoformat(s).astimezone(timezone.utc)
CLOCK = {}
def jump(scene):
    return {'goto': scene}

def scene(id, loc, sub, tz, clock, onEnter, commands, keep_clock=False, **kw):
    s = {'location': T(*loc), 'sublocation': T(*sub), 'tz': tz, 'checkpoint': True, 'onEnter': hindsight() + onEnter, 'commands': commands}
    s.update(kw)
    CLOCK[id] = utc(clock)
    if not keep_clock:  # scenes open on their canon date; hubs keep the running clock
        s['clockAt'] = CLOCK[id].strftime('%Y-%m-%dT%H:%M:%SZ'); s['clockMode'] = 'set'
    return id, s

HNL, HKG, MOW = 'Pacific/Honolulu', 'Asia/Hong_Kong', 'Europe/Moscow'
scenes = {}
def add(pair): scenes[pair[0]] = pair[1]
FADE = {'fade': 'out', 'ms': 1200}   # R3-06/14/27: engine fades to black; the next scene fades in

FLIGHT_BLACKOUT = [FADE, {'pause': 2000}]

def board_flight(view):
    return [*FLIGHT_BLACKOUT, {'view': view}, {'fade': 'in'}, {'sfx': 'plane'}]

PAUSE = {'pause': 1500}

# R3-24 (D-016): no instant game over. A wrong decision shows a crack (beat 1, per decision), then enters the
# shared fail arc of its loss type: closing in (beat 2, every option worse) and the end (beat 3), then the ending.
FAIL_ARC = {'LOSS_HAWAII_INTERCEPT': 'TRACED', 'LOSS_HAWAII_AUDIT': 'TRACED', 'LOSS_HAWAII_SUSPECT': 'TRACED', 'LOSS_TRACED': 'TRACED', 'LOSS_TRACED_PHONE': 'TRACED',
  'LOSS_ARRESTED_UK': 'ARRESTED', 'LOSS_ARRESTED_US': 'ARRESTED', 'LOSS_ARRESTED_MIRA': 'ARRESTED', 'LOSS_ARRESTED_ROUTE': 'ARRESTED', 'LOSS_ARRESTED_GATE': 'ARRESTED',
  'LOSS_ARRESTED_HOLDER': 'ARRESTED', 'LOSS_INTERCEPTED': 'ARRESTED', 'LOSS_SEIZED_LATAM': 'ARRESTED',
  'LOSS_EXTRADITED': 'EXTRADITED', 'LOSS_EXTRADITED_LATE': 'EXTRADITED', 'LOSS_EXTRADITED_ICELAND': 'EXTRADITED', 'LOSS_EXTRADITED_EUROPE': 'EXTRADITED',
  'LOSS_BURIED': 'BURIED', 'LOSS_ENDANGERED': 'ENDANGERED', 'LOSS_ENDANGERED_HOSTS': 'ENDANGERED',
  'LOSS_COMPROMISED': 'VILLAIN', 'LOSS_COMPROMISED_CHINA': 'VILLAIN', 'BAD_DUMP': 'VILLAIN', 'LOSS_DISCREDITED': 'VILLAIN'}
FAIL_USED = {}
def FAIL(ending, crack, tz):
    arc = FAIL_ARC[ending]
    FAIL_USED.setdefault((arc, tz), set()).add(ending)
    lines = [k for k in (crack, crack + 'a', crack + 'b') if k in L]
    assert lines, crack
    return S(*lines) + [{'set': {'fail_end': ending}}, {'sting': 'tension'}, {'goto': 'fa_' + arc.lower() + '_' + {HNL: 'hi', HKG: 'hk', MOW: 'ru'}[tz]}]
def fail_scenes():
    for (arc, tz), ends in FAIL_USED.items():
        a = 'FA-' + arc + '-'
        beat2 = S(*[a + n for n in ('201', '202', '203') if a + n in L])
        opts = [{'label': T(L[a + 'O' + n]['ja'], L[a + 'O' + n]['en']), 'actions': S(a + 'R' + n)} for n in '123']
        end = [{'if': {'flag': 'fail_end', 'eq': e}, 'then': [{'ending': e}]} for e in sorted(ends)]
        add(scene('fa_' + arc.lower() + '_' + {HNL: 'hi', HKG: 'hk', MOW: 'ru'}[tz], ('その後', 'Afterwards'), ('数日のうちに', 'Within days'), tz, '2013-01-01T00:00:00Z',
          beat2 + [{'prompt': T(L[a + 'Q']['ja'], L[a + 'Q']['en']), 'choice': opts}, {'time': 60 * 24 * 2}] + S(a + '301', a + '302') + end,
          [], keep_clock=True, checkpoint=False, music='silence'))


def cmd(verb, *targets, **kw):
    c = {'verb': verb, 'targets': list(targets)}; c.update(kw); return c

# =========================== PROLOGUE (R2) ===========================
# Chronological (R2-02). Nov–Dec 2012 at Kunia: the three pillars (R2-19), then "nobody else will".
# merge duplicate verbs into one command
def merge(sc):
    for s in sc.values():
        by = {}
        out = []
        for c in s['commands']:
            if c['verb'] in by and not c.get('fromItems'):
                by[c['verb']]['targets'] += c['targets']
            else:
                by[c['verb']] = c; out.append(c)
        s['commands'] = out

def opsec(prefix, slots, done_actions, tutorial):
    """OPSEC checks as chained choices (first contact spot only). Each choice carries the rest of the chain."""
    rest = [{'sfx': 'typing'}] + done_actions
    for key, (pja, pen, opts) in reversed(list(slots.items())):
        ch = []
        for (ok, ja, en, fja, fen) in opts:
            a = [say(fja, fen, 'ed_inner')] if tutorial else []
            if ok: a.append(safe(1, ja, en))
            else: a += [trace(WEIGHTS[key], ja, en, 'opsec'), {'set': {f'{prefix}_miss': True, 'hs_opsec': True}}]
            ch.append({'label': T(ja, en), 'actions': a + rest})
        if key == 'device':  # canon G2: a machine tied to you is LOSS_TRACED; the first slip is a warning (D-013)
            retry = [{'label': c['label'], 'actions': c['actions'] if o[0] else [*FAIL('LOSS_TRACED', 'FC-LOSS_TRACED-1', HNL)]} for c, o in zip(ch, opts)]
            ch = [c if o[0] else {'label': c['label'], 'actions': [say(o[3], o[4], 'ed_inner'), say('（待て。この端末は、僕の名前とつながっている。……やり直す）', '(Wait. This machine is tied to my name. …Start again.)', 'ed_inner'),
                  {'prompt': T(pja, pen), 'ui': 'laptop', 'choice': retry}]} for c, o in zip(ch, opts)]
        rest = [{'prompt': T(pja, pen), 'ui': 'laptop', 'choice': ch}]
    return rest
WEIGHTS = {'device': 12, 'network': 15, 'route': 10, 'key': 15, 'physical': 8}
def P3_slots(keys=('device', 'route')):
    import yaml
    y = yaml.safe_load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scenes', 'P_prologue.yaml')))
    sl = [s for s in y['scenes'] if s['id'] == 'P-03'][0]['opsec_slots']
    out = {}
    for k in keys:
        v = sl[k]
        out[k] = (v['prompt']['ja'], v['prompt']['en'], [(o['ok'], o['ja'], o['en'], o['feedback']['ja'], o['feedback']['en']) for o in v['options']])
    return out

pillars = {'all': ['ev_bulk_phone_records', 'ev_prism_slides', 'ev_xks_training']}
add(scene('pr_01_tunnel', ('クニア地下施設', 'Kunia "Tunnel"'), ('2012年11月　作業フロア', 'Nov 2012 — operations floor'), HNL, '2012-11-26T13:00:00-10:00',
  S('R2P-000', 'R2P-001', 'R2P-002', 'R2P-003'),
  [cmd('look',
     tgt('calls', 'ファイル1：通話記録の命令', 'File 1: the call-records order', S('R2P-010', 'R2P-011', 'R2P-012', 'R2P-013', 'R2P-014') + [{'prompt': T('この人に、何が起きている？', 'What is happening to this person?'), 'choice': [
        {'label': T('転職活動をしている', "They're looking for a new job"), 'actions': S('R2P-017') + [{'set': {'meta_retry': True}}]},
        {'label': T('重い病気を告げられた', "They've been given a serious diagnosis"), 'actions': S('R2P-015', 'R2P-016') + EVG('EV_BULK_PHONE_RECORDS')},
        {'label': T('引っ越しの準備をしている', "They're getting ready to move house"), 'actions': S('R2P-017') + [{'set': {'meta_retry': True}}]}]}], **{'if': '!ev_bulk_phone_records'}),
     tgt('prism', 'ファイル2：PRISMのスライド', 'File 2: the PRISM slides', S('R2P-020', 'R2P-021', 'R2P-022') + EVG('EV_PRISM_SLIDES'), **{'if': '!ev_prism_slides'}),
     tgt('xks', 'ファイル3：分析官の検索画面', "File 3: the analysts' search screen", S('R2P-030', 'R2P-031', 'R2P-032') + [{'prompt': T('検索欄に、何を入れる？', 'What to type into the search box?'), 'choice': [
        {'label': T('何も入れない。手を離す', 'Nothing. I take my hands off the keyboard'), 'actions': S('R2P-034') + [safe(2, '検索をしなかった', 'Did not run the search')]},
        {'label': T('昔の恋人のアドレス', "An ex's email address"), 'actions': S('R2P-035') + [trace(8, '私的な検索を記録に残した', 'Left a personal search in the logs', 'search')]},
        {'label': T('有名な記者のアドレス', "A well-known journalist's address"), 'actions': S('R2P-036') + [trace(5, '記者を検索した', 'Searched a journalist', 'search')]}]}] + S('R2P-033') + EVG('EV_XKS_TRAINING', 'EV_LOVEINT'), **{'if': '!ev_xks_training'})),
   cmd('look', tgt('logs', '自分が作った仕組みで閲覧記録を確かめる', 'Check the access log in the system I built',
     S('P-02-010', 'R4N-010') + [
       say('（いちばん下に、僕の名前。時刻と、さっき開いた三つのファイルが並んでいる）', '(My name at the bottom. Three timestamps, one for each file I just opened.)', 'ed_inner'),
       say('（誰かがこの画面を開けば、僕が何に気づいたかまで、見当がつく）', '(Anyone looking at this screen could piece together what I’ve just figured out.)', 'ed_inner')
     ] + EVG('EV_HEARTBEAT_LOGS'), once=True, **{'if': pillars})),
   cmd('move', tgt('next', '休憩室へ', 'To the break room', [jump('pr_02_break')], **{'if': {'all': [pillars, 'ev_heartbeat_logs']}})),
  ], art='hi_kunia_dusk', music='facility', ambience='office_hum'))

add(scene('pr_02_break', ('クニア地下施設', 'Kunia "Tunnel"'), ('休憩室', 'Break room'), HNL, '2012-11-28T12:10:00-10:00',
  S('P-01-001', 'P-01-020', 'P-01-021', 'R2P-050', 'R2P-051', 'R2P-052'),
  [cmd('look', tgt('clipping', 'ニュースの切り抜き', 'News clipping', S('R2P-053', 'R2P-054') + EVG('EV_DRAKE_FILE'), once=True)),
   cmd('think', tgt('who', '誰が、これを止める？', 'Who stops this?', S('R2P-060') + [{'prompt': T('誰が止める？', 'Who stops it?'), 'choice': [
        {'label': T('議会の情報委員会', 'The congressional intelligence committees'), 'actions': S('R2P-061')},
        {'label': T('裁判所', 'The courts'), 'actions': S('R2P-062')},
        {'label': T('誰も止めない。だから、自分が記者に渡す', 'Nobody will. So I’ll take it to the journalists'), 'actions': S('R2P-063', 'R2P-064') + [{'set': {'resolve': True}}]}]}], **{'if': {'all': ['ev_drake_file', '!resolve']}}),
     tgt('wait_go', '悶々と数日を過ごす', 'Spend a few restless days', [{'clockTo': '2012-12-01T19:30:00-10:00'}, say('（今日も同じ席で、冷めたコーヒーを飲んでいる。今夜こそ、最初の一通を書こう）', '(Same chair, same cold coffee. Tonight I’ll write that first message.)', 'ed_inner')], **{'if': {'all': ['resolve', {'time': {'lt': '2012-12-01T10:00:00Z'}}]}}),
   ), cmd('move', tgt('go', '家に帰る', 'Head home', [FADE, jump('h_home')], **{'if': {'all': ['resolve', {'time': {'gte': '2012-12-01T10:00:00Z'}}]}})),
  ], art='hi_kunia_dusk', music='facility', ambience='office_hum'))

# =========================== CHAPTER 1 (R2): HAWAII MISSION BOARD ===========================
PLAN_READY = {'all': ['chose_journalist', 'inf_i_network_is_evidence', 'inf_i_crypto_required']}
# R3-12 (05 spec): ten spots in three waves; one use = yellow (+4 next time), two = burned; the last spot is never offered.
SPOTS = {'mall': ('モールの駐車場', 'Mall parking lot', 'R2S-010', None), 'res': ('住宅街の路上', 'Residential street', 'R2S-011', None),
         'beach': ('ビーチパークの駐車場', 'Beach park lot', 'R2S-012', None), 'lib': ('図書館の前', 'Outside the library', 'R2S-013', None),
         'univ': ('大学の駐車場', 'University parking lot', None, 'x3_sent'), 'hotel': ('ホテルのロビーの外', 'Outside a hotel lobby', None, 'x3_got'),
         'harbor': ('港の駐車場', 'Harbour parking lot', None, 'x3_sent'), 'airport': ('空港近くの駐車場', 'Parking near the airport', None, 'booz'),
         'roof': ('ショッピングセンターの屋上駐車場', 'Shopping-centre rooftop parking', None, 'booz'), 'town': ('別の町の住宅街（車で90分）', 'A street in another town (90-minute drive)', None, 'booz')}
# A longer drive is always possible when every currently reachable spot has been used.
fresh_spots = [{'all': ([wave] if wave else []) + [{'not': {'flag': 'spot_' + key + '_uses', 'gte': 1}}]}
               for key, (_, _, _, wave) in SPOTS.items()]
SPOTS['other'] = ('まだ行ったことのない通り', 'An unfamiliar street', None, None)

def go_spot(k):
    if k == 'other':
        return tgt('spot_other', '遠回りして、まだ使っていない場所を探す', 'Drive farther to find a new spot', [
            {'set': {'last1': k, 'did_inbox': False, 'did_send': False}}, jump('h_spot_other')],
            **{'if': {'all': [PLAN_READY, {'not': {'any': fresh_spots}}]}})

    ja, en, line, wave = SPOTS[k]
    u = 'spot_' + k + '_uses'
    cond = [PLAN_READY, {'not': {'flag': u, 'gte': 2}}, {'flag': 'last1', 'ne': k}] + ([wave] if wave else [])
    return tgt('spot_' + k, ja + 'へ（通信）', en + ' (to make contact)', [
        {'if': {'flag': u, 'gte': 1}, 'then': S('R3S-001') + [trace(4, '前にも来た場所だ', 'Been here before', 'spot')],
         'else': [safe(1, '新しい場所から接続した', 'Connected from a fresh spot')]},
        {'inc': {u: 1}}, {'set': {'last1': k, 'did_inbox': False, 'did_send': False}}, jump('h_spot_' + k)], **{'if': {'all': cond}})

# Replies arrive while waiting at home (R3-26: moving never moves the calendar). Each reply has its canon date.
READY = ['x1', 'x2', 'x3', 'x4', 'x4b', 'x6', 'x7', 'x8']
REPLY_AT = {'x1': '2012-12-15T21:00:00-10:00', 'x2': '2013-01-06T21:00:00-10:00', 'x3': '2013-01-11T09:00:00-10:00', 'x4': '2013-01-12T21:00:00-10:00',
            'x4b': '2013-01-12T21:00:00-10:00', 'x6': '2013-04-25T21:00:00-10:00', 'x7': '2013-05-15T21:00:00-10:00', 'x8': '2013-05-16T21:00:00-10:00'}
COMMS = {  # notebook page "communications log" (R3-12 §5): one line per message
 'x1_out': ('12月　グリーンウォルドへ最初の一通。暗号化の設定を頼んだ', 'Dec: first message to Greenwald, asking him to set up encryption'),
 'x1_in': ('12/15　グリーンウォルドの返信。設定は、まだ', "Dec 15: Greenwald replies. Still not set up"),
 'x2_out': ('設定の手順を説明する動画を送った', 'Sent a how-to video for the setup'),
 'x2_in': ('1/6　グリーンウォルドから返事がない', 'Jan 6: no answer from Greenwald'),
 'x3_out': ('技術者に、ポイトラスの本物の鍵を頼んだ', "Asked a technologist for Poitras's real key"),
 'x3_in': ('1/11　仲介者が鍵を預かった。指紋は別の経路で', 'Jan 11: the go-between has the key; the fingerprint comes another way'),
 'x4_out': ('ポイトラスへ最初の暗号文（シチズンフォー）', 'First encrypted message to Poitras (Citizenfour)'),
 'x4b_in': ('ポイトラス：鍵がなくて返事ができない', "Poitras: no key, so she can't reply"),
 'x4_in': ('1/12　ポイトラス：話を聞かせて', 'Jan 12: Poitras: tell me more'),
 'x5_out': ('照合した鍵で、最初の見本を送った', 'Sent the first sample with the verified key'),
 'x6_in': ('4月末　グリーンウォルドが加わった。行き先は一週間前に', 'Late April: Greenwald is in. Tell them where a week ahead'),
 'x7_out': ('段取りを送った', 'Sent the plan'),
 'x7_in': ('5/15　ポイトラス：了解。ゲルマンからも連絡', "May 15: Poitras: confirmed. Gellman also wrote"),
 'x8_out': ('ゲルマンに返信した（ヴェラックス）', 'Replied to Gellman (as Verax)'),
 'x8_in': ('5/16　ゲルマン：概要の受領を確認', "May 16: Gellman acknowledged my outline"),
}
def comms(key):
    ja, en = COMMS[key]
    return {'note': {'id': 'COMMS_' + key, 'kind': 'fact', 'text': T('通信の記録｜' + ja, 'Comms log | ' + en)}}
def leave_spot():
    log = [{'if': {'all': [k + '_sent', '!log_' + k]}, 'then': [comms(k + '_out'), {'set': {'log_' + k: True}}]} for k in ['x1', 'x2', 'x3', 'x4', 'x5', 'x7', 'x8']]
    return [{'if': '!packed_up', 'then': S('R2S-021') + [{'set': {'packed_up': True}}]}] + log + [{'set': {'back_home': True}}, {'inc': {'outings': 1}}, jump('h_home')]
WAIT_ANY = {'any': [{'all': [k + '_sent', '!' + k + '_ready']} for k in READY]}
def next_night():
    # Cap the one-night step at the next scripted reply so it cannot skip an event.
    chain = []
    for key in reversed(READY):
        due = REPLY_AT[key]
        cutoff = datetime.fromtimestamp(datetime.fromisoformat(due).timestamp() - 86400, timezone.utc).isoformat()
        chain = [{'if': {'all': [key + '_sent', '!' + key + '_ready']}, 'then': [
            {'if': {'time': {'lt': cutoff}}, 'then': [{'time': 1440}], 'else': [{'clockTo': due}]}], 'else': chain}]
    return chain + [{'if': {'all': [key + '_sent', {'time': {'gte': due}}]}, 'then': [{'set': {key + '_ready': True}}]}
                    for key, due in REPLY_AT.items()] + [
        say('（また夜になった。今夜はどうする。車の鍵を指先で回す）', '(Another night. I turn the car key over in my hand. Do I go out?)', 'ed_inner')]

def wait_replies():
    mono = [{'if': {'flag': 'outings', 'eq': n}, 'then': S('R3R-01%d' % n)} for n in range(1, 5)] + [{'if': {'flag': 'outings', 'gte': 5}, 'then': S('R3R-015')}]
    waits = []
    for key, due in REPLY_AT.items():
        if key == 'x4b': continue  # shares the x4 delivery time
        previous = datetime.fromtimestamp(datetime.fromisoformat(due).timestamp() - 86400, timezone.utc).isoformat()
        waits.append({'if': {'all': [key + '_sent', '!' + key + '_ready']}, 'then': [
            {'if': {'time': {'lt': previous}}, 'then': [{'clockTo': due}] + S('R3R-001'),
             'else': [{'clockTo': due}, say('夜が来た。机の上には、昨夜と同じ場所に車の鍵。', 'Night again. The car keys lie where I left them on the desk.')]},
            {'set': {key + '_ready': True}}]})
    return waits + [{'if': 'x4b_sent', 'then': [{'set': {'x4b_ready': True}}]}] + mono + [{'set': {'back_home': False}}]

def inbox():
    """check messages: the first ready, unread reply"""
    chain = S('R2S-020')
    steps = [
      ('x1', S('R2X-015', 'R2X-016') + EVG('EV_CINCINNATUS_THREAD') + [{'clockTo': '2012-12-15T21:00:00-10:00'}]),
      ('x2', S('R2X-025', 'R2X-026') + EVG('EV_GPG_VIDEO') + [{'clockTo': '2013-01-06T21:00:00-10:00'}]),
      ('x3', S('R2X-035', 'R2X-036') + EVG('EV_KEY_FINGERPRINT') + [{'clockTo': '2013-01-11T09:00:00-10:00'}]),
      ('x4b', S('R2X-047') + [{'set': {'x4_sent': False, 'x4_ready': False, 'x4b_ready': False, 'x4b_sent': False, 'x4_nokey': False}}]),
      ('x4', S('R2X-045', 'R2X-046') + [{'clockTo': '2013-01-12T21:00:00-10:00'}]),
      ('x6', S('R2T-100', 'R2T-101', 'R2T-102', 'R2T-103') + EVG('EV_FOUR_TO_SIX_WEEKS') + [{'clockTo': '2013-04-25T21:00:00-10:00'}]),
      ('x7', [say('（返信）了解。待っている。', '(Reply) Understood. We\'ll be waiting.', 'poitras'),
         say('もう一通。ローラが紹介してくれた、ワシントン・ポストのバートン・ゲルマンからだ。', 'Another message. Laura put me in touch with Barton Gellman of The Washington Post.')] + S('R3G-002') + [{'set': {'mb6': True}}, {'clockTo': '2013-05-15T21:00:00-10:00'}]),
      ('x8', S('R2T-071') + [{'set': {'gellman_contact': True}}, {'clockTo': '2013-05-16T21:00:00-10:00'}]),
    ]
    for k, acts in reversed(steps):
        chain = [{'if': {'all': [k + '_ready', '!' + k + '_got']}, 'then': acts + [{'set': {k + '_got': True}}, comms(k + '_in')], 'else': chain}]
    return chain

def send_menu():
    """what can be sent depends on where the exchanges are"""
    return [
     {'if': '!x1_sent', 'then': S('R2X-010', 'R2X-011') + [{'prompt': T('最初の一通', 'The first message'), 'choice': [
        {'label': T('暗号化の設定だけを頼む', 'Ask only that he set up encryption'), 'actions': S('R2X-012') + [{'set': {'x1_sent': True}}, safe(2, '要件を書かずに暗号化を頼んだ', 'Asked for encryption without saying why')]},
        {'label': T('見たものを、そのまま書いて送る', 'Write out what I have seen and send it'), 'actions': S('C1-01-050') + [{'prompt': T('平文のまま送る？', 'Send it unencrypted?'), 'choice': [
            {'label': T('送る', 'Send'), 'actions': S('C1-01-051') + [trace(20, '暗号化なしで記者に用件を書いた', 'Wrote the details to a reporter without encryption'), *FAIL('LOSS_TRACED', 'FC-LOSS_TRACED-2', HNL)]},
            {'label': T('やめる', 'Cancel'), 'actions': []}]}]}]}],
     'else': [{'if': {'all': ['x1_got', '!x2_sent']}, 'then': S('R2X-020') + [{'set': {'x2_sent': True}}],
     'else': [{'if': {'all': ['x2_got', '!x3_sent']}, 'then': [{'if': 'inf_i_poitras_safe', 'then': S('R2X-030') + [{'set': {'x3_sent': True}}],
                                                                    'else': [say('（グリーンウォルドを待つか、別の誰かか。家で考えてからにしよう）', '(Wait for Greenwald, or someone else? Think it through at home first.)', 'ed_inner')]}],
     'else': [{'if': {'all': ['x3_got', '!x4_sent']}, 'then': S('R2X-040') + [{'prompt': T('送信の前に', 'Before sending'), 'choice': [
            {'label': T('返事用に、自分の公開鍵を添える', 'Attach my own public key for her reply'), 'actions': [{'set': {'x4_sent': True}}]},
            {'label': T('そのまま送る', 'Just send it'), 'actions': S('R2X-041') + [{'set': {'x4_sent': True, 'x4b_sent': True, 'x4_nokey': True}}]}]}],
     'else': [{'if': {'all': ['x4_got', '!x5_sent']}, 'then': [{'if': '!x5_checked', 'then': [
         {'if': '!inf_i_verify_then_send', 'then': [
             say('（返事をくれたのは、本当に彼女だろうか。いったん家に戻ろう）', '(Was that really her? Better go home and think.)', 'ed_inner')],
          'else': S('R2X-050') + [{'prompt': T('まだ照合していない。どうする？', 'Neither key is verified. What now?'), 'choice': [
             {'label': T('返信に添えられた鍵を信じて送る', 'Trust the key in the reply and send'), 'actions': S('R2X-055') + FAIL('LOSS_HAWAII_INTERCEPT', 'FC-LOSS_HAWAII_INTERCEPT-1', HNL)},
             {'label': T('もう一方の鍵で送る', 'Send with the other key'), 'actions': S('R2X-055') + FAIL('LOSS_HAWAII_INTERCEPT', 'FC-LOSS_HAWAII_INTERCEPT-2', HNL)},
             {'label': T('家に戻って確かめる', 'Go home to check first'), 'actions': leave_spot()}]}]}],
         'else': E('G1_CHANNEL') + [{'prompt': T('最初の見本の資料を、どの鍵で送る？', 'Which key for the first sample?'), 'choice': [
            {'label': T('鍵A', 'Key A'), 'actions': [
                say('〈ローラへ〉まず、資料の一部を送ります。誰の通信が、どこまで集められているのか、ご自身の目で確かめてください。', 'Laura, I’m sending a small sample. See for yourself whose communications are being collected, and on what scale.', 'ed'),
                {'set': {'x5_sent': True}}, safe(3, '照合した鍵で送った', 'Sent with the verified key')]},
            {'label': T('鍵B', 'Key B'), 'actions': S('R2X-056')},
            {'label': T('まだ送らない', 'Not yet'), 'actions': []}]}]}],
     'else': [{'if': {'all': ['x6_got', '!x7_sent']}, 'then': [{'if': {'all': ['mb5', 'mb8', 'ev_leak_hunt_speed', 'inf_i_where_first', 'inf_i_publish_after_exit']}, 'then': S('R2T-060') + plan_choices(),
                                                                    'else': [say('（段取りを決めるのは、渡すものを持ち出し、行き先を決めてから。今月のニュースの意味も、先に考えておきたい）', "(The plan comes after the material's out of the building and I know where I'm going. And I should think through what this month's news means first.)", 'ed_inner')]}],
     'else': [{'if': {'all': ['x7_got', '!x8_sent']}, 'then': [
         say('（彼には〈ヴェラックス〉と名乗る。ラテン語で、真実を語る者）', '(I sign it as Verax. Latin for truthful.)', 'ed_inner'),
         say('（送信）ローラからご紹介いただきました。私が見たのは、通信会社の記録と、ネット上の通信を収集する計画の内部資料です。取材をお願いしたい。まず、この概要が届いたか知らせてください。――ヴェラックス', '(Sent) Laura put me in touch. I’ve seen internal documents about the collection of phone records and online communications. I’d like you to investigate. Please let me know this outline reached you. — Verax', 'ed'),
         {'set': {'x8_sent': True}}],
     'else': [say('（今、送るべきものはない）', '(Nothing to send right now.)', 'ed_inner')]}]}]}]}]}]}]}]

def plan_choices():
    return E('G1d_PLAN') + [{'prompt': T('最初の記事は、いつ？', 'When does the first story run?'), 'choice': [
        {'label': T('自分が国を出て、記者と会ってから', 'After I leave the country and meet the journalists'), 'actions': S('R2T-061') + [{'set': {'plan_when': 'after_meet'}}, safe(3, '公開を出国後にした', 'Set publication for after leaving')]},
        {'label': T('出国の前。世論を先に味方につける', 'Before I leave, while I can still get the public on my side'), 'actions': [{'if': 'warn_suspect', 'then': [*FAIL('LOSS_HAWAII_SUSPECT', 'FC-LOSS_HAWAII_SUSPECT-1', HNL)], 'else': S('R2T-062', 'R2T-063') + [{'set': {'warn_suspect': True}}, {'heat': 5, 'reason': T('上司が様子をうかがった', 'The supervisor sounded me out')}]}]},
        {'label': T('記者に任せる', 'Leave it to the journalists'), 'actions': S('R2T-064') + [{'set': {'plan_when': 'open'}}, {'heat': 10, 'reason': T('公開の時期を自分で決めなかった', 'Left the timing of publication to others'), 'set': {'hs_timing': True}}]}]},
      {'if': {'flag': 'plan_when'}, 'then': [{'prompt': T('名前は、いつ明かす？', 'When should I reveal my name?'), 'choice': [
        {'label': T('記事がそろってから、自分で決める', 'Once the stories are out, I’ll decide when to come forward'), 'actions': [{'set': {'plan_identity': 'later'}}]},
        {'label': T('最初の記事と同時に', 'With the first story'), 'actions': [{'set': {'plan_identity': 'early'}}, {'heat': 5, 'reason': T('名乗る時期を急いだ', 'Planned to reveal my name too early'), 'set': {'hs_early': True}}]},
        {'label': T('最後まで出さない', 'Never'), 'actions': [{'set': {'plan_identity': 'never'}}, {'heat': 5, 'reason': T('同僚に疑いが向く段取りにした', 'Planned in a way that leaves colleagues under suspicion'), 'set': {'hs_never': True}}]}]},
        {'set': {'x7_sent': True}},
        {'if': {'flag': 'plan_when', 'eq': 'after_meet'}, 'then': [{'note': {'id': 'PS_PLAN', 'kind': 'fact', 'text': T('段取り（時期）：記事は、出国して記者と会ってから。到着後、二人の渡航に一週間の余裕をみて連絡する', 'Plan (timing): stories run after I leave and meet them; write on arrival, a week before their flight')}}],
         'else': [{'note': {'id': 'PS_PLAN', 'kind': 'fact', 'text': T('段取り（時期）：記者に任せた。いつ出るかは分からない', 'Plan (timing): left to the journalists. No one knows when the first story runs')}}]},
        {'if': {'flag': 'plan_identity', 'eq': 'later'}, 'then': [{'note': {'id': 'PS_PLAN_ID', 'kind': 'fact', 'text': T('段取り（名前）：記事がそろってから、自分で決める', 'Plan (name): I’ll decide when to come forward once the stories are out')}}]},
        {'if': {'flag': 'plan_identity', 'eq': 'early'}, 'then': [{'note': {'id': 'PS_PLAN_ID', 'kind': 'fact', 'text': T('段取り（名前）：最初の記事と同時に出す', 'Plan (name): with the first story')}}]},
        {'if': {'flag': 'plan_identity', 'eq': 'never'}, 'then': [{'note': {'id': 'PS_PLAN_ID', 'kind': 'fact', 'text': T('段取り（名前）：最後まで出さない', 'Plan (name): never')}}]}]}]

def task(id, ja, en, actions, **kw):
    return tgt(id, ja, en, actions, **kw)

CARDS = S('C1-04-001', 'C1-04-002', 'C1-04-010', 'C1-04-011', 'C1-04-003') + [
     {'prompt': T('カード1：電話会社に全通話の記録を出させる、裁判所の秘密命令', 'Card 1: A secret court order making a phone company hand over every call record'), 'choice': [
        {'label': T('記者に渡す', 'Give to the journalists'), 'actions': [{'inc': {'disclosure': 5}}] + S('C1-04-030')},
        {'label': T('ここで破る', 'Tear it up here'), 'actions': [{'inc': {'disclosure': -5}}] + S('C1-04-031') + [{'heat': 3, 'reason': T('記事の裏付けになる資料を減らした', 'Cut material the stories needed as proof')}]}]},
     {'prompt': T('カード2：ネット企業からの収集計画（PRISM）のスライド', 'Card 2: Slides on collection from internet companies (PRISM)'), 'choice': [
        {'label': T('記者に渡す', 'Give to the journalists'), 'actions': [{'inc': {'disclosure': 5}}] + S('C1-04-030')},
        {'label': T('ここで破る', 'Tear it up here'), 'actions': [{'inc': {'disclosure': -5}}] + S('C1-04-031') + [{'heat': 3, 'reason': T('記事の裏付けになる資料を減らした', 'Cut material the stories needed as proof')}]}]},
     {'prompt': T('カード3：国ごとの収集量を色分けした地図', 'Card 3: A map shading how much is collected from each country'), 'choice': [
        {'label': T('記者に渡す', 'Give to the journalists'), 'actions': [{'inc': {'disclosure': 5}}] + S('C1-04-030')},
        {'label': T('ここで破る', 'Tear it up here'), 'actions': [{'inc': {'disclosure': -5}}] + S('C1-04-031') + [{'heat': 3, 'reason': T('記事の裏付けになる資料を減らした', 'Cut material the stories needed as proof')}]}]},
     {'prompt': T('カード4：傍受で拾われた、見知らぬ誰かの私的な写真', 'Card 4: A stranger\'s private photo, picked up in collection'), 'choice': [
        {'label': T('記者に渡す', 'Give to the journalists'), 'actions': [{'inc': {'disclosure': -15}}] + S('C1-04-032') + [trace(5, '無関係な人の私的な写真を渡した', "Handed over a private person's photo")]},
        {'label': T('ここで破る', 'Tear it up here'), 'actions': [{'inc': {'disclosure': 5}}] + S('C1-04-033')}]},
     {'prompt': T('カード5：現場要員の名前が並ぶ一覧（中身は表示しない）', 'Card 5: A list naming field personnel (contents never shown)'), 'choice': [
        {'label': T('記者に渡す', 'Give to the journalists'), 'actions': [{'inc': {'disclosure': -30}}, {'set': {'gave_names': True}}] + S('C1-04-032') + [trace(15, '工作員の名前を渡した', 'Handed over the names of field personnel')]},
        {'label': T('ここで破る', 'Tear it up here'), 'actions': [{'inc': {'disclosure': 5}}] + S('C1-04-033')}]},
     {'prompt': T('公開の判断は誰がする？', 'Who decides what gets published?'), 'choice': [
        {'label': T('記者に任せる', 'The journalists'), 'actions': [{'inc': {'disclosure': 10}}]},
        {'label': T('自分で全部ネットに出す', 'Dump it all online myself'), 'actions': [*FAIL('BAD_DUMP', 'FC-BAD_DUMP-1', HNL)]}]},
     ] + S('C1-04-020')

after_c = 'clapper_done'
# Same order as the destination decision. Only show risks supported by collected clues.
DEST_CARDS = []
for index, clue in enumerate(('ev_drake_file', 'ev_five_eyes_doc', 'dest_eu', 'ev_leak_hunt_speed',
                              'dest_latam', 'dest_cr', 'dest_me', 'ev_hk_extradition_law'), start=1):
    advantage, risk = S(f'R3D-0{index}0', f'R3D-0{index}1')
    entry = {'advantage': advantage['say'], 'risk': risk['say'], 'clue': clue}
    if clue == 'ev_hk_extradition_law':
        entry['context'] = T(*EV['EV_HK_EXTRADITION_LAW'][:2])
    if clue == 'ev_leak_hunt_speed':
        entry['context'] = S('R3D-042')[0]['say']
    DEST_CARDS.append(entry)

add(scene('h_home', ('ワイパフの自宅', 'Home, Waipahu'), ('2012年12月〜2013年5月', 'Dec 2012 – May 2013'), HNL, '2012-12-01T20:00:00-10:00',
  [{'if': '!h_intro', 'then': S('R2P-070', 'R2H-000', 'R3H-001', 'R3H-002', 'R3H-003', 'R3H-004', 'R3H-005', 'R2H-001', 'R2H-003', 'R3H-006') + [{'set': {'h_intro': True}}]},
   {'if': {'all': [WAIT_ANY, '!weighed_visits']}, 'then': [
       say('（明日の夜には、返事が来ているかもしれない。……来ていなかったら？）', '(There might be an answer tomorrow night. And if there isn’t?)', 'ed_inner'),
       say('（受信箱をのぞくだけでも、車を見られる。近場を使い切れば、もっと遠くまで走ることになる）', '(Even a quick check puts my car out there. Once I’ve used every spot nearby, I’ll have to drive farther.)', 'ed_inner'),
       {'set': {'weighed_visits': True}}]},
   {'if': 'back_home', 'then': [{'set': {'back_home': False}}]},
   {'if': {'all': ['x3_sent', '!wave2']}, 'then': S('R3S-010') + [{'set': {'wave2': True}}]},
   {'if': {'all': [after_c, '!c_intro']}, 'then': S('R2C-022', 'R3S-011') + [{'set': {'c_intro': True, 'booz': True, 'x6_sent': True, 'x6_ready': True}}]}],
  [cmd('move', *[go_spot(k) for k in SPOTS],
     tgt('work', '職場へ', 'To work', [jump('p01_breakroom')], **{'if': {'all': ['x5_sent', '!' + after_c]}}),
     tgt('depart', '出発の夜へ', 'To the night of departure', [jump('h_depart')], **{'if': {'all': ['mb4', 'mb5', 'mb6', 'mb7', 'mb8', 'mb9', 'gellman_contact']}})),
   cmd('use',
     tgt('home_line', '家の回線で送れないか考える', 'Consider using my home connection', [say('（……いや、やめておく。回線の契約者は、僕だ）', '(…No. The account holder on this line is me.)', 'ed_inner')], once=True, **{'if': '!' + after_c}),
     task('mb_ogc', '法務部門に一度だけ問う（任意）', 'Ask the legal office once (optional)', [{'clockTo': '2013-04-05T10:00:00-10:00'}, {'set': {'ogc_asked': True}}] + S('R2T-030') + [{'if': 'mb5', 'then': S('R2T-032') + [{'heat': 10, 'reason': T('持ち出しの後に注目を集めた', 'Drew attention after carrying material out')}], 'else': S('R2T-031') + [{'inc': {'disclosure': 3}}]}, {'prompt': T('返事を読んで、どうする？', 'Having read the reply, what now?'), 'choice': [{'label': T('内部で訴え続ける。上司にも、監察にも書く', 'Keep pushing inside: write to my managers and the inspector general'), 'actions': [*FAIL('LOSS_BURIED', 'FC-LOSS_BURIED-1', HNL)]}, {'label': T('記者との準備を続ける', 'Carry on preparing with the journalists'), 'actions': []}]}], once=True, **{'if': {'all': [after_c, '!ogc_skip']}}),
     task('mb4', '渡すものを絞る（カード）', 'Decide what to hand over (cards)', E('G1c_SELECTION') + CARDS + [{'set': {'mb4': True}}], **{'if': {'all': [after_c, '!mb4']}}),
     task('mb5', '職場の外へ持ち出す', 'Get it out of the building', [{'if': '!mb4', 'then': S('R2T-042'),
        'else': [{'if': 'mb7', 'then': [{'if': 'warn_audit', 'then': [*FAIL('LOSS_HAWAII_AUDIT', 'FC-LOSS_HAWAII_AUDIT-1', HNL)], 'else': S('R2T-045', 'R2T-046') + [{'set': {'warn_audit': True}}]}],
                  'else': [{'dayBreak': True, 'clockTo': '2013-05-01T10:00:00-10:00'}, {'view': 'office'},
                     say('クニアの作業フロア。机に置いた合衆国憲法の冊子に、肘が当たる。向かいの席から「エド、ちょっといいか」。', 'Operations floor, Kunia. My elbow nudges the copy of the Constitution on my desk. Across the aisle someone calls, “Ed, got a minute?”'),
                     say('同僚の椅子を借りて、一緒に昨日の障害報告を読む。説明しているうちに、しばらく資料のことを忘れていた。', 'I borrow a chair and we go over yesterday’s outage report. Halfway through my explanation I realize I haven’t thought about the documents for a while.'),
                     say('席に戻る。記者に読んでほしい箇所を読み返す。一行読み飛ばして、また頭から読む。昼休みのあとも、そこに戻った。', 'Back at my desk, I read the passage I want the reporters to see. I skip a line and start again. After lunch I come back to the same passage.'),
                     {'clockTo': '2013-05-01T18:00:00-10:00', '_stamped': True},
                     say('夕方。机を片づける音がする。「明日も頼むな」。いつもどおり僕を当てにしている声だった。', 'Evening. Desks are being cleared. “Give me a hand tomorrow?” He sounds the way he always does when he’s counting on me.'),
                     *S('HI8-01'), {'pause': 850}, *S('HI8-02', 'HI8-03', 'HI8-04'),
                     say('キューブをポケットにしまい、選んだ資料の最後の分を持って職場を出た。駐車場まで来て、ようやく「また明日」と返したかどうかが気になった。', 'I pocket the cube and leave work with the last of the material I chose. Only in the car park do I wonder whether I said “See you tomorrow” back.'),
                     {'view': 'home'}, say('家に着いて靴を脱ぐ。しばらく車の鍵を握ったまま座っていた。', 'At home I kick off my shoes. I sit for a while with the car keys still in my hand.'),
                     {'set': {'mb5': True, 'office_echo': True}}]}]}], **{'if': {'all': [after_c, '!mb5']}}),
     task('withdraw', '休職の申請を取り下げる', 'Withdraw the leave request', S('R2T-047') + [{'time': 60 * 24}, {'set': {'mb7': False, 'leave_ok': False, 'warn_audit': False}}, {'heat': 5, 'reason': T('休職の申請を取り下げた', 'Withdrew the leave request')}], **{'if': {'all': ['mb7', 'warn_audit', '!mb5']}}),
     task('mb8', '行き先を決める', 'Choose where to go', [{'clockTo': '2013-05-14T21:00:00-10:00'}] + S('R2T-050') + E('G4_DESTINATION') + [{'ui': 'destinations', 'prompt': T('どこへ飛ぶ？', 'Where to fly?'), 'choice': [
        {'label': T('米国内で記者と会う', 'Meet the journalists inside the US'), 'actions': [*FAIL('LOSS_ARRESTED_US', 'FC-LOSS_ARRESTED_US-1', HNL)]},
        {'label': T('英国などの同盟国（ガーディアンのロンドン）', "An allied country (the Guardian's London)"), 'actions': [*FAIL('LOSS_ARRESTED_UK', 'FC-LOSS_ARRESTED_UK-1', HNL)]},
        {'label': T('欧州の国', 'A European country'), 'actions': [*FAIL('LOSS_EXTRADITED_EUROPE', 'FC-LOSS_EXTRADITED_EUROPE-1', HNL)]},
        {'label': T('アイスランド', 'Iceland'), 'actions': [*FAIL('LOSS_EXTRADITED_ICELAND', 'FC-LOSS_EXTRADITED_ICELAND-1', HNL)]},
        {'label': T('中南米かアフリカの国', 'A country in Latin America or Africa'), 'actions': [*FAIL('LOSS_SEIZED_LATAM', 'FC-LOSS_SEIZED_LATAM-1', HNL)]},
        {'label': T('中国かロシア', 'China or Russia'), 'actions': [*FAIL('LOSS_DISCREDITED', 'FC-LOSS_DISCREDITED-1', HNL)]},
        {'label': T('中東の国', 'A country in the Middle East'), 'actions': S('R3D-093')},
        {'label': T('香港', 'Hong Kong'), 'actions': S('R2T-051') + [{'set': {'mb8': True}}]}]}], **{'if': {'all': [after_c, '!mb8', 'ev_leak_hunt_speed']}}),
     task('mb7', '休職を申請する', 'Request leave', [{'if': {'time': {'lt': '2013-05-17T10:00:00-10:00'}},
         'then': [{'dayBreak': True, 'clockTo': '2013-05-17T10:00:00-10:00', '_stamped': True}, {'view': 'office'}, say('―― 2013年5月17日 ――', '— May 17, 2013 —')],
         'else': [{'view': 'office'}]},
        say('クニア。上司の机の前で、もう一度、手元の紙に目を落とした。', 'Kunia. At my supervisor’s desk, I look down at the paper in my hands again.')] + S('R2T-080') + E('G3c_CARRY') + E('G3b_LEAVE') + [{'prompt': T('理由の欄に、何と書く？', 'What goes in the reason field?'), 'choice': [
        {'label': T('てんかんの治療のため', 'Treatment for epilepsy'), 'actions': S('C1-07-010', 'C1-07-011', 'C1-07-012') + EVG('EV_EPILEPSY_RECORD') + [{'set': {'mb7': True, 'leave_ok': True}}, safe(3, '本当の理由で休職を取った', 'Took leave for a true reason')]},
        {'label': T('短い休暇（すぐ戻る）', 'A short holiday (back soon)'), 'actions': [{'set': {'mb7': True, 'leave_ok': True}}, {'heat': 20, 'reason': T('すぐ戻ると嘘をついた', 'Said I would be back soon'), 'set': {'hs_leave': True}}]},
        {'label': T('何も書かずに辞める', 'Quit without a reason'), 'actions': [{'set': {'mb7': True, 'leave_ok': True}}, {'heat': 25, 'reason': T('突然辞めた', 'Quit out of the blue'), 'set': {'hs_leave': True}}]}]},
        {'if': '!mb6', 'then': [{'heat': 10, 'reason': T('段取りの前に職場を離れた', 'Left work before the plan was agreed'), 'set': {'hs_drip': True}}]}, {'view': 'home'}], **{'if': {'all': [after_c, '!mb7']}}),
     task('mb9', 'リンゼイに残す言葉', 'What to leave Lindsay', [{'if': '!mb7', 'then': S('R2T-090', 'R2T-091') + [{'if': '!warn_note', 'then': [{'set': {'warn_note': True}}, {'heat': 5, 'reason': T('リンゼイが様子に気づきかけた', 'Lindsay almost noticed something')}]}],
        'else': [{'clockTo': '2013-05-19T22:00:00-10:00'}] + S('R2T-090') + E('G3_LINDSAY') + [{'prompt': T('何を残す？', 'What to leave behind?'), 'choice': [
            {'label': T('出張だというメモだけ', 'A note saying it is a work trip'), 'actions': S('C1-07-040', 'C1-07-041') + EVG('EV_LINDSAY_NOTE') + [{'set': {'mb9': True}}]},
            {'label': T('本当のことを話す', 'Tell her the truth'), 'actions': S('C1-07-030') + [{'prompt': T('それでも話す？', 'Tell her anyway?'), 'choice': [
                {'label': T('話す', 'Tell her'), 'actions': [*FAIL('LOSS_ENDANGERED', 'FC-LOSS_ENDANGERED-1', HNL)]}, {'label': T('話さない', "Don't"), 'actions': []}]}]}]}]}], **{'if': {'all': [after_c, '!mb9', 'told_trip']}}),
     task('no_ogc', '法務には問わないと決める', 'Decide not to ask the legal office', S('R2T-115') + [{'set': {'ogc_skip': True}}], **{'if': {'all': ['ogc_idea', '!ogc_asked', '!ogc_skip']}})),
   cmd('talk', tgt('lindsay', 'リンゼイ（出張のこと）', 'Lindsay (about the trip)', S('R3L-001', 'R3L-002', 'R3L-003', 'R3L-004') + [{'set': {'told_trip': True}}], once=True, **{'if': 'mb7'})),
   cmd('look',
     tgt('article', '保存した記事（グリーンウォルドとポイトラス）', 'Saved articles (Greenwald and Poitras)', S('R3H-010', 'C1-01-030', 'C1-01-031', 'C1-01-032', 'R3H-011') + EVG('EV_POITRAS_BINNEY_ARTICLE'), {'ja': ['記事', '新聞'], 'en': ['article', 'newspaper']}, once=True),
     tgt('dest', '行き先の候補（8枚のカード）', 'Destination cards (eight)', S('R3D-000'), **{'if': after_c}),
     tgt('news', '5月13日のニュース', 'The news, May 13', [{'clockTo': '2013-05-13T19:00:00-10:00'}] + S('R2T-020', 'R2T-021') + EVG('EV_LEAK_HUNT_SPEED'), once=True, **{'if': 'mb5'}),
     tgt('cables', 'ニュースの保存（2011年の公電）', 'Saved news (the 2011 cables)', S('R2T-110', 'R2T-111') + EVG('EV_CABLEGATE_LESSON'), once=True),
     tgt('medical', '診断書と休暇の規程', 'The diagnosis and the leave rules', S('R2T-113') + EVG('EV_EPILEPSY_RECORD'), once=True, **{'if': after_c}),
     tgt('card', '白いカードとペン', 'A blank card and a pen', [{'clockTo': '2013-05-19T21:00:00-10:00'}] + S('R2T-112') + EVG('EV_LINDSAY_NOTE'), once=True, **{'if': {'all': ['mb7', '!mb9']}}),
     tgt('briefing', '職場の説明資料', 'The work briefing', S('R2T-010', 'R2T-011') + EVG('EV_LEAVE_ACCESS_REVIEW'), once=True, **{'if': after_c})),
   cmd('decide', tgt('journalist', '記者を選ぶ', 'Choose the journalist', S('R4J-001') + [{'prompt': T('誰に渡す？', 'Who gets it?'), 'choice': [
        {'label': T('グリーンウォルド（監視を書き続けるコラムニスト）', 'Greenwald (the columnist who keeps writing about surveillance)'), 'actions': S('R4J-010') + [{'set': {'chose_journalist': True}}]},
        {'label': T('大手紙の記者', 'A reporter at a big paper'), 'actions': S('R4J-011')},
        {'label': T('議会の情報委員会の事務所', "A congressional intelligence committee's office"), 'actions': S('R4J-012')}]}],
        board='MB1', after='ev_poitras_binney_article', **{'if': {'all': ['ev_poitras_binney_article', '!chose_journalist']}})),
   cmd('think',
     tgt('wait_night', 'ひと晩だけ様子を見る', 'Give it one night', next_night(), **{'if': WAIT_ANY}),
     tgt('wait', 'しばらく受信箱のことは忘れる', 'Leave the inbox alone for a while', wait_replies(), **{'if': WAIT_ANY}),
     think_target('I_CRYPTO_REQUIRED'), think_target('I_NETWORK_IS_EVIDENCE'), think_target('I_LET_JOURNALISTS_JUDGE'),
     think_target('I_POITRAS_SAFE', ('C1-01-040',)),
     think_target('I_VERIFY_THEN_SEND'),
     tgt('check_keys', '鍵を照合する', 'Check the keys', S('R2X-050', 'R2X-051', 'R2X-052', 'R2X-053', 'R2X-054') + [{'set': {'x5_checked': True}}], once=True, **{'if': {'all': ['x4_got', 'inf_i_verify_then_send']}}),
     tgt('legal', '内側に、合法な道はあるか？', 'Is there a lawful route inside?', S('R2T-114', 'R2T-115') + [{'set': {'ogc_idea': True}}], once=True, **{'if': {'all': [after_c, 'ev_drake_file']}}),
     think_target('I_INTERNAL_FUTILE'), think_target('I_CARRY_BEFORE_LEAVE'), think_target('I_PUBLISH_AFTER_EXIT'),
     think_target('I_HK_BUYS_TIME'), think_target('I_WHERE_FIRST'), think_target('I_TRUE_COVER'), think_target('I_IGNORANCE_PROTECTS')),
  ], music='hawaii', ambience='hawaii_night', keep_clock=True))

for k, (ja, en, line, wave) in SPOTS.items():
    add(scene('h_spot_' + k, ('オアフ島', 'Oahu'), (ja, en), HNL, '2012-12-01T21:00:00-10:00',
      ([say('いつもの道を外れ、知らない通りを何本も抜けた。ようやく、明かりの消えた店を見つけた。', 'I left my usual route miles back. Finally, a shop with its lights out.')] if k == 'other' else []) + [{'if': 'office_echo', 'then': [
        *S('HI8-05'),
        say('膝の上で画面が灯る。下書きの一行目を二度読んだ。職場でも同じことをした。指を止めて、ひとつあくびをする。', 'The screen lights up on my knees. I read the first line of my draft twice. Same thing I did at work. My fingers stop and I let myself yawn.'),
        {'set': {'office_echo': False}}]}] + S('R2S-001', *([line] if line else [])) + [{'if': '!booted', 'then': S('R2S-002') + opsec('spot', P3_slots(), [{'set': {'booted': True}}], True) + S('R3S-002'), 'else': S('R2S-003')}] +
      ([{'if': {'flag': 'spot_res_uses', 'gte': 2}, 'then': S('R2S-023')}] if k == 'res' else []),
      [cmd('use',
         tgt('inbox', '受信箱', 'Inbox', [{'set': {'did_inbox': True}}] + inbox(), **{'if': '!did_inbox'}),
         tgt('send', '新規メッセージ', 'New message', [{'set': {'did_send': True}}] + send_menu(), **{'if': '!did_send'}),
         tgt('research', '行き先の下調べ', 'Research destinations', [
            *S('R3D-094'), {'set': {'dest_eu': True}}, {'note': {'id': 'DEST_EU', 'kind': 'fact', 'text': T(L['R3D-094']['ja'], L['R3D-094']['en'])}},
            *S('R3D-095'), {'set': {'dest_latam': True}}, {'note': {'id': 'DEST_LATAM', 'kind': 'fact', 'text': T(L['R3D-095']['ja'], L['R3D-095']['en'])}},
            *S('R3D-096'), {'set': {'dest_cr': True}}, {'note': {'id': 'DEST_CR', 'kind': 'fact', 'text': T(L['R3D-096']['ja'], L['R3D-096']['en'])}},
            *S('R3D-097'), {'set': {'dest_me': True}}, {'note': {'id': 'DEST_ME', 'kind': 'fact', 'text': T(L['R3D-097']['ja'], L['R3D-097']['en'])}},
            *S('R3D-098', 'C1-07-035'), *EVG('EV_HK_EXTRADITION_LAW'),
            safe(2, '自宅以外の回線で調べた', 'Researched away from the home line')], **{'if': {'all': [after_c, '!dest_cr']}})),
       cmd('move', tgt('leave', '離れる', 'Leave', leave_spot())),
      ], music='opsec', ambience='hawaii_night', keep_clock=True))

# 3/12 — the lie (Hawaii climax before departure). Reuses the former prologue lines.
add(scene('p01_breakroom', ('クニア地下施設', 'Kunia "Tunnel"'), ('休憩室　2013年3月12日', 'Break room — Mar 12, 2013'), HNL, '2013-03-12T07:40:00-10:00',
  S('R2C-001', 'P-01-002'),
  [cmd('look',
     tgt('tv', 'テレビ', 'TV', S('P-01-010', 'R4N-006', 'P-01-011', 'P-01-012', 'P-01-013', 'P-01-014', 'P-01-015') + EVG('EV_CLAPPER_TESTIMONY') + [{'time': 4}], {'ja': ['中継', '公聴会'], 'en': ['hearing', 'television']}, **{'if': '!ev_clapper_testimony'})),
   cmd('talk',
     tgt('kay', 'ケイ', 'Kay', [{'if': 'talked_kay', 'then': [{'if': 'raised_kay', 'then': S('P-01-045') + [trace(3, '休憩室で答弁の話を蒸し返した', 'Brought up the testimony again in the break room')], 'else': S('P-01-040', 'P-01-041', 'P-01-042') + [{'set': {'raised_kay': True}}]}], 'else': S('P-01-030', 'P-01-031', 'P-01-032') + [{'set': {'talked_kay': True}}]}], {'ja': ['同僚', 'ナカムラ'], 'en': ['coworker', 'nakamura']})),
   cmd('move', tgt('desk', '自席へ', 'To my desk', [{'if': 'ev_clapper_testimony', 'then': [jump('p02_desk')], 'else': S('P-01-060')}])),
  ], art='hi_kunia_dusk', music='facility', ambience='office_hum'))

add(scene('p02_desk', ('クニア地下施設', 'Kunia "Tunnel"'), ('作業フロア　3月12日', 'Operations floor — Mar 12'), HNL, '2013-03-12T13:00:00-10:00',
  S('P-02-001', 'P-02-002'),
  [cmd('look', tgt('monitor', 'モニター（閲覧の記録）', 'Monitors (the access logs)', S('P-02-010', 'P-02-011') + EVG('EV_HEARTBEAT_LOGS'), {'ja': ['画面'], 'en': ['screen']}),
     tgt('heatmap', '集計ツールの世界地図', "The tally tool's world map", S('R2C-010', 'R2C-011', 'R2C-012', 'R2C-013') + EVG('EV_BOUNDLESS_INFORMANT') + [
        say('（これだけの通信を、局だけで集めているのか。ほかに誰が見ている？）', '(Is the NSA collecting all this on its own? Who else sees it?)', 'ed_inner')]),
     tgt('partners', '同盟機関のページ', 'Partners page', S('C1-03b-020', 'C1-03b-021') + EVG('EV_FIVE_EYES_DOC'), **{'if': 'ev_boundless_informant'})),
   cmd('think',
     think_target('R_LIE', ('P-02-030', 'P-02-031', 'P-02-032', 'P-02-033')),
     tgt('hunch', '何かが噛み合わない', "Something doesn't fit", S('P-02-020'), **{'if': '!inf_r_lie'}),
   ), cmd('move', tgt('go_home', '帰る', 'Go home', S('R3C-001') + [FADE, jump('p03_car')], **{'if': {'all': ['inf_r_lie', 'ev_five_eyes_doc']}})),
  ], art='hi_kunia_dusk', music='facility', ambience='office_hum'))

# R3-06: the resolve is spoken in the car, after a cut to black.
add(scene('p03_car', ('クニアの駐車場', 'Kunia parking lot'), ('3月12日　夜　車の中', 'Mar 12, night — in the car'), HNL, '2013-03-12T19:30:00-10:00',
  S('R2C-020', 'R2C-021') + [{'set': {'clapper_done': True}}, {'sting': 'decision'}],
  [cmd('move', tgt('home', '家に帰る', 'Drive home', [jump('h_home')]))], music='hawaii', ambience='hawaii_night'))

# Departure night — climax 1: build-up (last night), the release (security line), quiet (the window).
add(scene('h_depart', ('ワイパフの自宅', 'Home, Waipahu'), ('2013年5月19日　最後の夜', 'May 19, 2013 — the last night'), HNL, '2013-05-19T23:30:00-10:00',
  S('R2D-001', 'R2D-002', 'R2D-003') + [{'bgm': 'hawaii_last_night'}],
  [cmd('think', tgt('lindsay', 'リンゼイのこと', 'About Lindsay', S('R2D-004'), once=True)),
   cmd('move', tgt('go', '朝、家を出る', 'Morning: leave the house', S('R2D-010') + [jump('h_airport')])),
  ], music='hawaii', ambience='hawaii_night'))

add(scene('h_airport', ('ホノルル国際空港', 'Honolulu Intl. Airport'), ('2013年5月20日', 'May 20, 2013'), HNL, '2013-05-20T09:00:00-10:00',
  S('R2D-020', 'R2D-021') + [{'bgm': None}],
  [cmd('show', tgt('passport', '旅券を出す', 'Hand over my passport', S('R2D-022', 'R2D-023') + [{'set': {'cleared': True}}, {'sting': 'relief'}], once=True)),
   cmd('move', tgt('board', '香港行きに搭乗', 'Board for Hong Kong', board_flight('takeoff') + S('R2D-030', 'R2D-031') +
         [{'view': 'night'}] + S('R3C-010') + [*FLIGHT_BLACKOUT, {'view': 'kowloon'}, {'fade': 'in'}] + S('R3C-011') + [jump('c2_01_room')], **{'if': 'cleared'})),
  ], music='hawaii', ambience='airport'))

# =========================== CHAPTER 2 (R2): HONG KONG WAIT, INTERVIEWS, REVEAL, ESCAPE ===========================
# 5/21–6/2 wait (R2-06): secure the room, the Post's 72h demand (G1b), invite the journalists and set the protocol yourself.
SIGN_STEP = {'prompt': T('目印に何を持つ？', 'What to hold as the signal?'), 'choice': [
   {'label': T('新聞を脇に挟む', 'A newspaper under my arm'), 'actions': S('C2-01-081') + [{'if': '!sign_paper', 'then': [{'set': {'sign_paper': True}}, trace(3, 'ありふれた目印を考えた', 'Considered a signal anyone might carry', 'sign')]}]},
   {'label': T('名札を胸につける', 'A name badge on my chest'), 'actions': S('C2-01-082') + [{'if': '!sign_badge', 'then': [{'set': {'sign_badge': True}}, trace(8, '名乗る目印を考えた', 'Considered a signal that names you', 'sign')]}]},
   {'label': T('赤いバラを胸に挿す', 'A red rose in my lapel'), 'actions': S('C2-01-083') + [{'if': '!sign_rose', 'then': [{'set': {'sign_rose': True}}, trace(5, '目立つ目印を考えた', 'Considered a showy signal', 'sign')]}]},
   {'label': T('揃っていないルービックキューブを持つ', 'A scrambled Rubik\'s Cube in my hand'), 'actions': S('C2-01-084') + [{'set': {'sign_chosen': True}}, safe(2, '目立たず確かな目印を選んだ', 'Picked a signal that is clear but innocent')]}]}

def step(flag, prompt, opts):
    """one part of the meeting plan; a wrong pick costs trace once and leaves the part open"""
    ch = []
    for ok, ja, en, line, n, key in opts:
        if ok: ch.append({'label': T(ja, en), 'actions': S(line) + [{'set': {flag: True}}, safe(1, ja, en)]})
        else: ch.append({'label': T(ja, en), 'actions': S(line) + [{'if': '!' + flag + '_' + key, 'then': [{'set': {flag + '_' + key: True}}, trace(n, ja, en, 'rv')]}]})
    return {'if': '!' + flag, 'then': [{'prompt': T(*prompt), 'choice': ch}]}

INVITE = S('R2W-030', 'R2W-031') + [
  step('rv_place', ('会う場所をどこにする？', 'Where should the meeting be?'), [
    (False, 'ホテルのロビーの真ん中', 'The middle of the hotel lobby', 'R2W-033', 5, 'lobby'),
    (True, 'ミラの3階、レストラン近くの大きなワニの置物の横', 'The Mira, 3rd floor: by the big alligator near the restaurant', 'R2W-032', 0, ''),
    (False, '部屋番号を伝えて、直接来てもらう', 'Give them the room number', 'R2W-034', 8, 'room')]),
  {'if': 'rv_place', 'then': [step('rv_fallback', ('10時に会えなかったら？', 'If we miss each other at 10:00?'), [
    (False, '来るまで待ち続ける', 'Keep waiting until they come', 'R2W-037', 5, 'wait'),
    (False, '部屋の電話にかけてもらう', 'Have them ring the room phone', 'R2W-038', 8, 'phone'),
    (True, 'その場を離れ、10時20分に同じ場所へ戻る', 'Leave, and come back to the same spot at 10:20', 'R2W-036', 0, '')])]},
  {'if': {'all': ['rv_place', 'rv_fallback', '!sign_chosen']}, 'then': S('C2-01-080') + [SIGN_STEP]},
  {'if': {'all': ['rv_place', 'rv_fallback', 'sign_chosen']}, 'then': [step('rv_phrase', ('合言葉は？', 'The passphrase?'), [
    (True, '問い「レストランは何時に開く？」答え「正午。でも料理がまずいから、やめておけ」', 'Q: "What time does the restaurant open?" A: "At noon. But don\'t go, the food is bad."', 'R2W-039', 0, ''),
    (False, '問い「グリーンウォルドさん？」答え「そうだ」', 'Q: "Mr. Greenwald?" A: "Yes."', 'R2W-040', 8, 'name')])]},
  {'if': {'all': ['rv_place', 'rv_fallback', 'sign_chosen', 'rv_phrase']}, 'then': S('R2W-041') + EVG('EV_ALLIGATOR_PROTOCOL', 'EV_RUBIKS_CUBE') + [{'set': {'invite_done': True}}, {'note': {'id': 'PS_MEET', 'kind': 'fact', 'text': T('面会：6/3 10:00 ミラ3階のワニの横。会えなければ離れて10:20に戻る。キューブ。合言葉「レストランは何時に？」「正午。でも料理がまずい」', 'Meeting: June 3, 10:00, by the alligator on the Mira\'s 3rd floor. If missed, leave and return at 10:20. The cube. "What time does the restaurant open?" "At noon, but the food is bad."')}}]}]

# D-032. The visitor has a perfectly ordinary reason to know the name.
# Neither reaction is evidence of a pursuer. Remember the sound for the CNN story.
TRAY = [{'clockTo': '2013-05-21T20:30:00+08:00'}] + S('R6-TRAY-01') + [
    {'sfx': 'knock'}, {'pause': 720}, *S('R6-TRAY-02', 'R6-TRAY-03'),
    {'if': 'door_pillows', 'then': S('R6-TRAY-05'), 'else': S('R6-TRAY-06')},
    *S('R6-TRAY-04'),
    {'prompt': T('ドアの向こうで、返事を待っている。', 'Someone is waiting for an answer.'), 'choice': [
        {'label': T('ドア越しに用件を聞く', 'Ask what they need through the door'), 'actions': [
            {'if': 'phone_unplugged', 'then': S('R6-TRAY-07', 'R6-TRAY-08')},
            {'sfx': 'trolley'}, *S('R6-TRAY-09', 'R6-TRAY-12', 'R6-TRAY-13'), {'set': {'heard_trolley': True}}]},
        {'label': T('息をひそめて、耳を澄ます', 'Hold still and listen'), 'actions': [
            {'pause': 900}, *S('R6-TRAY-10'), {'sfx': 'footsteps'}, {'pause': 1300},
            {'sfx': 'knock'}, *S('R6-TRAY-11', 'R6-TRAY-14', 'R6-TRAY-12')]}]},
    {'set': {'tray_visit': True}}]
CNN = S('R6-CNN-01') + [{'if': 'tray_visit', 'then': [
    {'if': 'heard_trolley', 'then': [{'sfx': 'trolley'}] + S('R6-CNN-02'), 'else': [
        {'sfx': 'knock'}, {'pause': 720},
        say('壁の向こうで、三度、ノック。隣の部屋だ。あの晩と同じ間隔。', 'Three knocks through the wall. Next door. The same rhythm as that first night.')]},
    *S('R6-CNN-03'),
    {'if': 'heard_trolley', 'then': S('R6-CNN-04'), 'else': [
        say('テレビの音を絞る。隣の客が返事をするのを、僕は待っている。', 'I turn the volume down. I catch myself waiting for the guest next door to answer.')]}]}]

add(scene('c2_01_room', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('香港・尖沙咀　5月21日〜', 'Tsim Sha Tsui, Hong Kong — from May 21'), HKG, '2013-05-21T15:00:00+08:00',
  S('C2-000', 'R2W-001', 'C2-01-001', 'R2W-002'),
  [cmd('look',
     tgt('door', 'ドア', 'Door', S('C2-01-010') + [{'prompt': T('ドアの隙間をどうする？', 'The gap under the door?'), 'choice': [{'label': T('枕を並べて塞ぐ', 'Line it with pillows'), 'actions': S('C2-01-012') + [{'set': {'door_pillows': True}}, safe(2, 'ドアの隙間を枕で塞いだ', 'Blocked the door gap with pillows')]}, {'label': T('気にしない', 'Leave it'), 'actions': [trace(3, 'ドアの隙間を開けたままにした', 'Left the gap under the door open', 'door')]}]}], **{'if': '!door_pillows'}),
     tgt('window', '窓', 'Window', S('C2-01-030')),
     tgt('roving', 'FBIの捜査を報じた新聞記事（2006年）', 'Newspaper article on the FBI investigation (2006)', S('R2W-070', 'R2W-071') + EVG('EV_PHONE_MIC'), once=True),
     tgt('ethics', '報道倫理の記事を読む', 'Read up on press ethics', S('C1-06-020', 'C1-06-021') + EVG('EV_POST_PRACTICE'), once=True, **{'if': 'ev_post_72h_refusal'})),
   cmd('use',
     tgt('phone', 'ホテルの電話のコードを抜く', "Unplug the hotel phone", S('C2-01-020') + [{'set': {'phone_unplugged': True}}, safe(2, '部屋の電話の線を抜いた', 'Unplugged the room phone')], once=True),
     tgt('laptop', 'ノートPC（暗号チャット）', 'Laptop (encrypted chat)', [{'if': {'all': [{'flag': 'mira_days', 'gte': 3}, '!ev_post_72h_refusal']}, 'then': S('C2-01-070', 'C1-06-011', 'C1-06-012', 'C1-06-013') + EVG('EV_POST_72H_REFUSAL'),
        'else': [{'if': {'flag': 'mira_days', 'gte': 12}, 'then': S('C2-01-060', 'C2-01-061') + [{'set': {'arrival_chat_read': True}}]}]}], **{'if': {'any': [{'all': [{'flag': 'mira_days', 'gte': 3}, '!ev_post_72h_refusal']}, {'all': [{'flag': 'mira_days', 'gte': 12}, '!arrival_chat_read']}]}}),
     tgt('invite', '記者を香港に呼ぶ（会う段取り）', 'Invite the journalists (the meeting plan)', INVITE, **{'if': {'all': ['post_decided', '!invite_done']}})),
   cmd('move', tgt('outside', '外へ出る', 'Go outside', S('C2-01-040') + [trace(5, '待機中に外出した', 'Went out while waiting', 'outside'), {'time': 60}], once=True),
     tgt('alligator', 'ワニの置物の前へ（6/3 朝）', 'To the alligator (June 3 morning)', [{'time': 1}, jump('c2_02_alligator')], **{'if': {'all': ['invite_done', 'arrival_chat_read', {'flag': 'mira_days', 'gte': 12}]}})),
   cmd('think', tgt('wait', '部屋にこもり、連絡を待つ', 'Stay in the room and wait for word', S('C2-01-050') + TRAY + [{'time': 60 * 24 * 3}, {'set': {'mira_days': 3}},
       say('三日が過ぎた。ノートPCの画面が、小さく光った。', 'Three days later. The laptop screen blinks: something new.')], **{'if': {'flag': 'mira_days', 'lt': 3}}),
     tgt('home', 'リンゼイのこと', 'About Lindsay', S('R2W-050', 'R2W-051'), once=True),
     tgt('wait2', '記者が来るまでの日々をやり過ごす', 'Pass the days until the journalists arrive', [{'if': 'post_gave_all', 'then': [{'time': 60 * 24 * 7}], 'else': [{'time': 60 * 24 * 9}]}, {'set': {'mira_days': 12}},
       say('日付だけが進んでいく。六月二日の夜、ノートPCに新しい暗号文が届いた。', 'Only the date moves. On the night of June 2, a new encrypted message reaches the laptop.')], **{'if': {'all': ['invite_done', {'flag': 'mira_days', 'lt': 12}]}}),
     tgt('wait_x', '記者が来るまでの日々をやり過ごす', 'Pass the days until the journalists arrive', S('R2W-060'), **{'if': {'all': ['post_decided', '!invite_done']}}),
     think_target('I_PUBLISH_ON_TIME'),
     tgt('post', 'ワシントン・ポストとの交渉を決める', 'Decide on the Washington Post', S('C1-06-030') + E('G1b_POST') + [{'prompt': T('ワシントン・ポストにすべてを託すか', 'Still give everything to the Post?'), 'choice': [
        {'label': T('ワシントン・ポストに全部渡し、掲載を待つ', 'Give the Washington Post everything and wait'), 'actions': S('C1-06-031') + [{'heat': 15, 'reason': T('掲載を待つ間に不在が気づかれた', 'The absence was noticed while waiting for the Post'), 'set': {'hs_post': True}}, {'time': 60 * 24 * 2}, {'set': {'post_decided': True, 'post_gave_all': True}}]},
        {'label': T('主軸はポイトラスとグリーンウォルド。ゲルマンにはPRISMだけ', 'Lead with Poitras and Greenwald; Gellman gets PRISM only'), 'actions': S('C1-06-032') + [{'set': {'post_decided': True, 'plan_lead': True}}, {'inc': {'disclosure': 5}}]}]}], **{'if': {'all': ['ev_post_72h_refusal', '!post_decided']}})),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_room'))

rv_ok = S('C2-02-041', 'C2-02-042', 'C2-02-050', 'C2-02-051') + [{'set': {'met': True}}, {'time': 30}, jump('c2_03_rules')]
add(scene('c2_02_alligator', ('ミラ・ホテル 3階', 'The Mira, 3rd floor'), ('6月3日 9:50', 'June 3, 9:50'), HKG, '2013-06-03T09:50:00+08:00',
  S('C2-02-001', 'C2-02-002'),
  [cmd('think',
     tgt('wait10', '10時まで待つ', 'Wait until 10:00', [{'clockTo': '2013-06-03T10:00:00+08:00'}] + S('C2-02-020') + [{'set': {'first_failed': True}}], **{'if': '!first_failed'}),
     tgt('decide', '誰も来ない。どうする？', 'Nobody came. What now?', E('G4b_RENDEZVOUS') + [{'prompt': T('誰も来ない。どうする？', 'Nobody came. What now?'), 'choice': [
        {'label': T('このまま待ち続ける', 'Keep waiting here'), 'actions': S('C2-02-025') + [{'if': '!rv_linger', 'then': [{'set': {'rv_linger': True}}, trace(5, '面会場所に長く留まった', 'Lingered at the meeting point', 'linger')]}]},
        {'label': T('ロビーを歩いて二人を探す', 'Walk the lobby looking for them'), 'actions': S('C2-02-023') + [{'if': '!rv_search', 'then': [{'set': {'rv_search': True}}, trace(8, '人の顔をのぞいて歩いた', 'Walked around peering at faces', 'linger')]}]},
        {'label': T('部屋に戻り、今日はあきらめる', 'Go back to the room and give up for today'), 'actions': S('C2-02-024', 'C2-02-026')},
        {'label': T('一度離れて、10時20分に戻る', 'Leave, and come back at 10:20'), 'actions': [{'clockTo': '2013-06-03T10:20:00+08:00'}, safe(2, '手順どおり一度離れた', 'Left and came back, as agreed')] + S('C2-02-030') + [{'prompt': T('男が近づいてくる。「……レストランは、何時に開く？」', 'The man approaches. "…What time does the restaurant open?"'), 'choice': [
           {'label': T('「正午だよ。でも、やめておいたほうがいい。料理がまずいから」', '"At noon. But don\'t go there. The food is bad."'), 'actions': rv_ok},
           {'label': T('「さあ、知らないな」', '"No idea, sorry."'), 'actions': S('C2-02-045', 'C2-02-046') + [trace(5, '合言葉を間違えた', 'Got the recognition line wrong', 'rv'), {'time': 60 * 24}]},
           {'label': T('「グリーンウォルドさんですね？」', '"You\'re Mr. Greenwald, right?"'), 'actions': S('C2-02-045', 'C2-02-046') + [trace(10, '公共の場で記者の名を口にした', "Said a journalist's name aloud in public", 'rv'), {'time': 60 * 24}]}]}]}]}], **{'if': 'first_failed'})),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_lobby'))

add(scene('c2_03_rules', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('6月3日', 'June 3'), HKG, '2013-06-03T10:50:00+08:00',
  S('C2-03-001', 'C2-03-002', 'C2-03-003'),
  [cmd('look',
     tgt('roving', 'FBIの捜査を報じた新聞記事（2006年）', 'Newspaper article on the FBI investigation (2006)', S('R2W-070', 'R2W-071') + EVG('EV_PHONE_MIC'), once=True, **{'if': {'all': ['ev_minibar', '!ev_phone_mic']}}),
     tgt('journalists', '記者たち', 'Journalists', S('C2-03-010') + EVG('EV_MINIBAR')),
     tgt('ceiling', '天井', 'Ceiling', [say('机の真上に、煙感知器。天井の隅の暗がり。', 'A smoke detector right above the desk. A dark corner of the ceiling.')] + EVG('EV_RED_HOOD'))),
   cmd('talk', tgt('phones', 'グリーンウォルド（携帯のこと）', 'Greenwald (about phones)', S('C2-03-020', 'R6-COLD-01', 'C2-03-021', 'C2-03-022') + E('G5_ROOM') + [{'prompt': T('携帯をどうする？', 'The phones?'), 'choice': [
        {'label': T('電源を切って、ミニバーの冷蔵庫へ', 'Switch it off and put it in the minibar fridge'), 'actions': [
            {'set': {'phones_away': True}}, *S('R6-COLD-02'), {'pause': 650}, {'sfx': 'compressor'}, *S('R6-COLD-03', 'R6-COLD-04'),
            safe(3, '携帯を会話の場から遠ざけた', 'Moved the phone away from the conversation')]},
        {'label': T('机の上に置いたままでいい', 'Leave them on the desk'), 'actions': S('R6-DESK') + [trace(12, '記者の携帯を部屋に置いたまま話した', "Talked with the journalists' phones in the room", 'phones')]}]}], once=True)),
   cmd('use', tgt('laptop', 'ノートPC（パスワード入力）', 'Laptop (enter passphrase)', E('G5b_PASSWORD') + [{'prompt': T('パスワードを打つ', 'Enter the passphrase'), 'ui': 'terminal', 'choice': [
        {'label': T('そのまま打つ', 'Just type'), 'actions': [trace(12, '人のいる部屋で覆わずにパスワードを入力した', 'Typed a passphrase uncovered with others in the room', 'typed')]},
        {'label': T('赤い布を頭とノートPCにかぶせる', 'Pull a red cloth over my head and the laptop'), 'actions': S('C2-03-030', 'C2-03-031', 'C2-03-032') + [{'set': {'hood_used': True}}, safe(3, '赤い布で入力を隠した', 'Hid the typing under a red cloth')]}]}])),
   cmd('think', think_target('I_PHONES_ARE_MICS'), think_target('I_ROOM_IS_WATCHED'),
     tgt('next', '取材を始める', 'Begin the interviews', [jump('c2_04_interview')], **{'if': {'any': ['phones_away', 'hood_used']}})),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_room'))

# Interview sessions (R2-08): who are you / why now / what do you want, then MacAskill tests the story.
add(scene('c2_04_interview', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('6月3日〜4日　取材', 'June 3–4 — interviews'), HKG, '2013-06-03T14:00:00+08:00',
  S('R2I-001', 'R4N-001'),
  [cmd('talk',
     tgt('who', '取材1：あなたは誰か', 'Session 1: who are you?', S('R2I-010', 'R2I-011', 'R2I-012') + [{'prompt': T('「契約社員が、なぜそこまで見られる？」', '"Why could a contractor see that much?"'), 'choice': [
        {'label': T('「システム管理者だった。誰が何を見たかまで見える仕事だ」', '"I was a systems administrator. The job lets you see who looked at what."'), 'actions': S('R2I-013') + [{'set': {'s1_done': True}}]},
        {'label': T('「言えない。資料を見れば分かる」', '"I can\'t say. The documents speak for themselves."'), 'actions': S('R2I-014')},
        {'label': T('「もっと上の立場だった、と話を大きくする」', 'Make my position sound bigger than it was'), 'actions': S('R2I-015') + [{'inc': {'disclosure': -3}}]}]}], **{'if': '!s1_done'}),
     tgt('why', '取材2：なぜ今か', 'Session 2: why now?', S('R2I-020') + [{'prompt': T('「なぜ今なんだ。なぜ君が？」', '"Why now? Why you?"'), 'choice': [
        {'label': T('「長官が議会で『いいえ』と答えた。中の誰も正さなかった。なら、外で決めてもらう」', '"The director told Congress \'No.\' Nobody inside corrected it. So the public has to decide."'), 'actions': S('R2I-021', 'R2I-022', 'R2I-023') + [{'set': {'s2_done': True}}, {'inc': {'disclosure': 5}}]},
        {'label': T('「NSAに思い知らせたい」', '"I want to teach the NSA a lesson."'), 'actions': S('R2I-024')},
        {'label': T('「歴史に名前を残したい」', '"I want my name in the history books."'), 'actions': S('R2I-025')}]}], **{'if': {'all': ['s1_done', '!s2_done']}}),
     tgt('you', '取材3：君自身は？', 'Session 3: and you?', S('R2I-030') + [{'prompt': T('「君自身は、どうなりたい？」', '"What do you want to happen to you?"'), 'choice': [
        {'label': T('「僕のことは書かなくていい。計画のことを書いてほしい」', '"Don\'t write about me. Write about the programs."'), 'actions': S('R2I-031', 'R2I-032', 'R2I-033') + [{'set': {'s3_done': True}}] + S('R2I-040') + [{'clockTo': '2013-06-04T09:30:00+08:00'}]},
        {'label': T('「英雄として迎えられたい」', '"I want to be welcomed as a hero."'), 'actions': S('R2I-034')}]}], **{'if': {'all': ['s2_done', '!s3_done']}}),
     tgt('macaskill', 'マカスキル（6/4）', 'MacAskill (June 4)', [{'clockTo': '2013-06-04T10:00:00+08:00'}] + S('C2-04-001', 'C2-04-010', 'C2-04-011', 'C2-04-012') + [{'prompt': T('「その前は？」', '"And before that?"'), 'choice': [
        {'label': T('「CIAの本部で技術職。その前は、メリーランドのNSA関連施設で警備を」', '"Tech work at CIA headquarters. Before that, security at an NSA-linked site in Maryland."'),
         'actions': [say('……経歴は筋が通っている。あとは書類で確かめたい。', '…The story holds together. Now I want to see it on paper.', 'macaskill'), {'set': {'mac_ok': True}}]},
        {'label': T('「それは言えない」', '"I can\'t say."'),
         'actions': [say('それでは、信じようがない。経歴を言えない情報源の話は、記事にできない。', "Then I've no way to believe you. A source who can't give his own history isn't a story.", 'macaskill')]}]}], **{'if': {'all': ['s3_done', '!mac_ok']}})),
   cmd('show', tgt('ids', '古い身分証と外交旅券のコピー', 'Old IDs and the diplomatic passport copy', S('C2-04-020') + [{'set': {'verified': True}}], **{'if': 'mac_ok'}),
     tgt('archive', '全文書の一覧', 'The full archive index', S('C2-04-021') + [{'inc': {'disclosure': -5}}], once=True, **{'if': 'mac_ok'})),
   cmd('think', tgt('next', '最初の記事を待つ', 'Wait for the first story', [jump('c2_05_story')], **{'if': 'verified'})),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_room'))

# The news follows the plan the player made in Hawaii (R2-07), and each item is followed by a think step (R2-09).
on_plan = {'flag': 'plan_when', 'eq': 'after_meet'}
plan_holds = think_target('I_PLAN_HOLDS')
plan_holds['if'] = {'all': [plan_holds['if'], on_plan]}
add(scene('c2_05_story', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('6月6日（香港時間）', 'June 6, Hong Kong time'), HKG, '2013-06-06T07:00:00+08:00',
  S('C2-05-001'),
  [cmd('look', tgt('tv', 'テレビ', 'TV', S('R2N-010', 'C2-05-020') + EVG('EV_HEADLINES') + [{'if': on_plan, 'then': S('R2N-001') + [safe(5, '段取りどおりに記事が出た', 'The first story ran to plan')],
                     'else': S('R2N-002') + [pursuit(15, '段取りのないまま記事が出た', 'The story ran with no plan in place')]}] + S('C2-05-002') + CNN +
  [pursuit(10, '最初の記事が出た', 'The first story ran'), {'if': 'gave_names', 'then': S('C2-05-050', 'C2-05-051') + [pursuit(10, '名簿の件で、裏切り者探しになった', 'The names list turned it into a traitor hunt')]}, {'time': 60}], once=True)),
   cmd('think', think_target('I_HUNT_BEGINS')),
   cmd('talk', tgt('greenwald', 'グリーンウォルド', 'Greenwald', S('C2-05-040', 'R5-ANSWER'), once=True, **{'if': 'ev_headlines'})),
   cmd('move', tgt('next', 'PRISMの続報を待つ', 'Wait for the PRISM story', S('R5-PRISM') + [jump('c2_05b_prism')], **{'if': 'ev_headlines'})),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_room'))

add(scene('c2_05b_prism', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('6月7日（香港時間）', 'June 7, Hong Kong time'), HKG, '2013-06-07T08:00:00+08:00',
  S('R2N-020') + [{'if': {'flag': 'plan_identity', 'eq': 'early'}, 'then': S('R2N-030')}],
  [cmd('look', tgt('tv', 'テレビ', 'TV', S('C2-05-010') + [{'if': 'plan_lead', 'then': S('R2N-021'), 'else': S('R2N-022')}] + [{'time': 30}], once=True)),
   cmd('use', tgt('laptop', 'ノートPC（ハワイの知らせ）', 'Laptop (news from home)', S('C2-05-029', 'C2-05-030', 'C2-05-031') + [{'if': '!ev_nsa_police_visit', 'then': [pursuit(5, '捜査員がハワイの家を訪ねた', 'Investigators came to the house in Hawaii')]}] + EVG('EV_NSA_POLICE_VISIT'), once=True, **{'if': '!ev_nsa_police_visit'})),
   cmd('think', plan_holds),
   cmd('move', tgt('next', '午後の取材へ', 'To the afternoon session', S('R2N-031') + [jump('c2_06_alarm')])),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_room'))

add(scene('c2_06_alarm', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('6月7日　取材中', 'June 7 — mid-interview'), HKG, '2013-06-07T15:00:00+08:00',
  [{'sfx': 'alert'}] + S('C2-06-001', 'C2-06-003', 'C2-06-002') + EVG('EV_FIRE_ALARM') + E('G5c_ALARM'),
  [cmd('move', tgt('corridor', '廊下に出る', 'Into the corridor', S('C2-06-010') + [{'heat': 10, 'reason': T('警報に反応して廊下に出た', 'Went into the corridor when the alarm sounded'), 'set': {'hs_corridor': True}}], once=True)),
   cmd('call', tgt('front', 'フロントに電話', 'Call the front desk', [{'if': 'phone_unplugged', 'then': [say('コードを差し直す。', 'I plug the phone back in.'),
        {'if': 'heard_trolley', 'then': [say('（あの晩、これを抜いたせいで、わざわざ部屋まで人が来た）', '(The night I unplugged this, they sent somebody up to my door.)', 'ed_inner')]}]}] + S('C2-06-020', 'C2-06-021') + [{'if': 'phone_unplugged', 'then': [
       say('受話器を戻し、またコードを抜いた。', 'I hang up and unplug it again.')]}], once=True)),
   cmd('think', think_target('I_VERIFY_BEFORE_REACTING'),
     tgt('wait', '待つ', 'Wait', S('C2-06-030') + [jump('c2_07_reveal')])),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_room'))

# The reveal is a struggle across two days (R2-08). Climax 2: build-up (silence), the take, a quiet beat after.
weighed = {'any': ['rv_lindsay', 'rv_gg', 'rv_tv']}
add(scene('c2_07_reveal', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('6月8日〜9日', 'June 8–9'), HKG, '2013-06-08T09:00:00+08:00',
  S('R2R-001', 'C2-05-011', 'C2-05-021') + EVG('EV_COLLEAGUE_SUSPICION') + [{'if': {'flag': 'plan_identity', 'eq': 'never'}, 'then': S('R2R-002')}] + E('G6_REVEAL'),
  [cmd('think',
     tgt('lindsay', 'リンゼイのこと', 'About Lindsay', S('R2R-010', 'R2R-011') + [{'set': {'rv_lindsay': True}}], once=True, **{'if': '!revealed'}),
     think_target('I_REVEAL_ON_OWN_TERMS', ('C2-07-010', 'C2-07-011')),
     tgt('sleep', '一晩、考える', 'Sleep on it', S('R2R-043') + [{'clockTo': '2013-06-09T08:00:00+08:00'}] + S('R2R-040', 'C2-05-012', 'R2R-041', 'R2R-042') + [{'set': {'slept': True}}], **{'if': {'all': [weighed, '!slept']}}),
     tgt('stay_hidden', '名乗らずに待つ', 'Stay anonymous and wait', S('C2-07-040') + [{'inc': {'disclosure': -15}}, {'set': {'colleagues_questioned': True}}, {'time': 60 * 6}], once=True, **{'if': {'all': ['slept', '!revealed']}})),
   cmd('talk',
     tgt('greenwald', 'グリーンウォルドに相談する', 'Talk it over with Greenwald', S('R2R-020', 'R2R-021', 'R2R-022', 'R2R-023') + [{'set': {'rv_gg': True}}], once=True, **{'if': '!revealed'}),
     tgt('poitras', 'ポイトラス（カメラの前へ）', 'Poitras (in front of the camera)', [{'bgm': None}] + S('R2R-050', 'C2-07-020') + E('G6_REVEAL') + [{'prompt': T('カメラの前で、名乗るか', 'Give my name on camera?'), 'choice': [
        {'label': T('名乗る', 'Give my name'), 'actions': S('C2-07-021', 'C2-07-022') + [
            say('29歳です。ハワイで、ブーズ・アレン・ハミルトンの社員として、NSAのコンピューター基盤を担当していました。', 'I’m 29. I worked on NSA infrastructure in Hawaii as an analyst for Booz Allen Hamilton.', 'ed'),
            say('その仕事で、何が見えたんですか。', 'What could you see from that position?', 'greenwald'),
            say('管理者の仕事をしていると、いろんな部署の仕事が見えてくるんです。最初は、何かおかしいと思っても、ひとつひとつは説明がつく。', 'As an administrator you see across departments. At first, when something bothers you, you can explain each case away.', 'ed'),
            say('でも、毎日それを見ていると、だんだん全体が見えてくる。何の疑いもかけられていない人たちの通信まで、集めている。', 'Then, day after day, a picture emerges. We’re collecting communications from people who aren’t even suspected of anything.', 'ed'),
            say('どこまで許すのか。監視される側の人たちに、まず何が行われているかを知ってもらわないと、その話すらできません。', 'How far should that go? The people under surveillance can’t even debate that until they know what’s being done.', 'ed'),
            {'set': {'revealed': True}}, {'inc': {'disclosure': 10}}, {'sfx': 'shutter'}, {'sting': 'decision'}] + S('R2R-060', 'R2R-061')},
        {'label': T('まだだ。カメラを止めてもらう', 'Not yet. Ask her to stop the camera'), 'actions': [say('ポイトラスは、黙ってカメラを下ろした。', 'Poitras lowers the camera without a word.')]}]}], **{'if': {'all': ['inf_i_reveal_on_own_terms', 'slept', '!revealed']}})),
   cmd('look', tgt('tv', 'テレビ', 'TV', S('R2R-030', 'R2R-031') + [{'set': {'rv_tv': True}}], once=True, **{'if': '!revealed'}),
     tgt('preview', 'カメラのプレビュー', 'Camera preview', S('C2-07-030', 'C2-07-031') + EVG('EV_VIDEO_BACKGROUND'))),
   cmd('move',
     tgt('leave_early', '映像が出る前にホテルを出る', 'Leave before the video goes live',
         S('R5-DOOR', 'R5-ASK', 'R5-REPLY', 'R5-BAG') + [{'set': {'early_plan': True, 'packed': True}}],
         once=True, **{'if': 'revealed'}),
     tgt('next', '部屋で公開を待つ', 'Stay in the room until publication',
         [{'if': '!early_plan', 'then': S('R5-STAY')}, {'clockTo': '2013-06-10T03:00:00+08:00'}] +
         S('R2R-062') + [pursuit(20, '名前と顔を公表した', 'Name and face went public'), jump('c2_08_escape')], **{'if': 'revealed'})),
  ], art='hk_mira_1014', music='hk_hotel', ambience='hotel_room'))

# Mira escape (R2-10, spec §5): 25 in-game minutes, counted in the flag esc; the lobby fills by the clock.
def tick(n):
    return [{'time': n}, {'inc': {'esc': n}}, {'if': {'flag': 'esc', 'gte': 25}, 'then': S('R2E-050') + [*FAIL('LOSS_ARRESTED_MIRA', 'FC-LOSS_ARRESTED_MIRA-1', HKG)]}]
def lobby_pass():
    return [{'if': {'flag': 'esc', 'lt': 10}, 'then': S('R2E-033') + [safe(2, '人の少ないうちにロビーを抜けた', 'Crossed the lobby while it was still quiet')],
      'else': [{'if': {'flag': 'esc', 'lt': 18}, 'then': [{'if': 'disguised', 'then': S('R2E-034') + [{'heat': 10, 'reason': T('記者のいるロビーを通った', 'Walked past reporters in the lobby')}],
                                                       'else': S('R2E-035') + [{'heat': 20, 'reason': T('ロビーで目撃された', 'Seen in the lobby'), 'set': {'hs_lobby': True}}]}],
               'else': [{'if': 'disguised', 'then': S('R2E-035') + [{'heat': 20, 'reason': T('記者で埋まったロビーを通った', 'Walked through a lobby full of reporters'), 'set': {'hs_lobby': True}}],
                         'else': S('C2-08-040') + [{'heat': 40, 'reason': T('変装せずに記者の群れを通った', 'Walked through the press pack undisguised'), 'set': {'hs_lobby': True}}]}]}]}]
car = S('R2E-040', 'R2E-041', 'C2-08-090') + [{'if': '!tidied', 'then': S('R2E-045') + [{'heat': 10, 'reason': T('部屋に残したメモが報じられた', 'Notes left in the room were reported')}]}, {'sting': 'relief'}, jump('c3_01_lawyer')]
add(scene('c2_08_escape', ('ミラ・ホテル 1014号室', 'The Mira, Room 1014'), ('6月10日 11:30', 'June 10, 11:30'), HKG, '2013-06-10T11:30:00+08:00',
  S('C2-08-001', 'R2E-001', 'R2E-002') + [{'if': 'early_plan', 'then': S('R5-READY')}] + E('G7_LEAVE_MIRA') + [{'bgm': 'chase'}],
  [cmd('call', tgt('lawyer', '記者に頼み、弁護士と車を手配する', 'Ask the journalists to arrange a lawyer and a car', [{'prompt': T('どうやって連絡する？', 'How to reach them?'), 'choice': [
        {'label': T('ノートPCの暗号チャットで', 'Encrypted chat on the laptop'), 'actions': S('R2E-010', 'R2E-011') + [{'set': {'esc_lawyer': True}}, {'if': 'early_plan', 'then': tick(1), 'else': tick(4)}]},
        {'label': T('部屋の電話で、記者の部屋に', "The room phone, to the journalists' room"), 'actions': S('R2E-012', 'R2E-010', 'R2E-011') + [{'set': {'esc_lawyer': True}}, trace(5, 'ホテルの交換台を通して連絡した', 'Called through the hotel switchboard', 'phones')] + tick(4)}]}], **{'if': '!esc_lawyer'})),
   cmd('use',
     tgt('pack', '荷物をまとめる', 'Pack', [{'prompt': T('何を持っていく？', 'What to take?'), 'choice': [
        {'label': T('ノートPCと記憶カード、着替え一枚', 'Laptop, memory cards, one change of clothes'), 'actions': S('R2E-015') + [{'set': {'packed': True}}, safe(2, '荷物を最小限にした', 'Packed light')] + tick(3)},
        {'label': T('全部持っていく', 'Everything'), 'actions': S('R2E-016') + [{'set': {'packed': True}}, {'heat': 5, 'reason': T('大荷物でホテルを出た', 'Left the hotel with heavy luggage'), 'set': {'hs_bags': True}}] + tick(6)}]}], **{'if': '!packed'}),
     tgt('disguise', '見た目を少し変える', 'Change my appearance a little', S('R2E-020') + [{'set': {'disguised': True}}] + tick(5), once=True),
     tgt('tidy', '部屋に何も残さない', 'Leave nothing in the room', S('R2E-025') + [{'set': {'tidied': True}}] + tick(3), once=True),
     tgt('checkout', 'チェックアウトする', 'Check out', [{'prompt': T('どうやって？', 'How?'), 'choice': [
        {'label': T('ロビーに降り、フロントで普通に', 'Go down and do it at the front desk'), 'actions': tick(3) + lobby_pass() + S('R2E-036') + [{'set': {'checked': True, 'via_lobby': True}}]},
        {'label': T('部屋の電話でフロントに告げ、精算はカードで', 'Phone the desk from the room; settle on the card'), 'actions': S('R2E-037') + [{'set': {'checked': True}}] + tick(2)},
        {'label': T('何も告げずに消える', 'Vanish without a word'), 'actions': S('R2E-038') + [{'set': {'checked': True}}, pursuit(20, 'ホテルが客の失踪を届け出た', 'The hotel reported a missing guest')]}]}], **{'if': {'all': ['packed', '!checked']}})),
   cmd('look', tgt('lobby', 'ロビーの様子を探る', 'Check the lobby', [{'if': {'flag': 'esc', 'lt': 10}, 'then': S('R2E-030'), 'else': [{'if': {'flag': 'esc', 'lt': 18}, 'then': S('R2E-031'), 'else': S('R2E-032')}]}] + EVG('EV_PRESS_SWARM') + tick(1)),
     tgt('door', 'ドアの外', 'Outside the door', S('R2E-042'))),
   cmd('think',
     tgt('stay', 'もう少し様子を見る', 'Wait and see a little longer', tick(5) + [{'set': {'hs_stay': True}}])),
   cmd('move', tgt('out', '部屋を出る', 'Leave the room', [{'if': '!esc_lawyer', 'then': S('R2E-043'), 'else': [{'if': '!checked', 'then': S('R2E-044'), 'else': [{'if': 'via_lobby', 'then': tick(1) + car, 'else': [{'prompt': T('どこから出る？', 'Which way out?'), 'choice': [
        {'label': T('客用エレベーターでロビーを抜ける', 'Guest lift, through the lobby'), 'actions': tick(2) + lobby_pass() + car},
        {'label': T('階段で別の階へ。従業員用の通路から裏手へ', 'Stairs to another floor, then the service corridor out the back'), 'actions': S('R2E-039') + tick(3) + [safe(2, '人目のない経路で出た', 'Left by an unwatched route')] + car},
        {'label': T('記者が出ていくのを待ってから', 'Wait until the reporters leave'), 'actions': tick(8) + lobby_pass() + car}]}]}]}]}], **{'if': 'packed'})),
  ], art='hk_mira_1014', music='chase', ambience='hotel_room', countdown={'until': '2013-06-10T11:55:00+08:00', 'label': T('ロビーが埋まるまで', 'Until the lobby fills')}))

# =========================== CHAPTER 3 (R2): SAFE FLATS, DISPOSAL, THE COUNTER ===========================
add(scene('c3_01_lawyer', ('九龍', 'Kowloon'), ('6月10日 午後', 'June 10, afternoon'), HKG, '2013-06-10T14:00:00+08:00',
  S('C3-000', 'R2K-001', 'C3-01-002', 'C3-01-003'),
  [cmd('ask', tgt('where', 'ティボに：どこへ？', 'Tibbo: where to?', S('C3-01-010', 'R2K-002', 'C3-01-011', 'R4N-002') + EVG('EV_TIBBO_ADVICE', 'EV_HELPERS_STATUS'), once=True)),
   cmd('talk', tgt('wong', 'ウォン弁護士', 'Mr. Wong', S('C3-01-020'), **{'if': 'ev_tibbo_advice'})),
   cmd('look', tgt('news', '夜のニュース', 'Evening news', S('C3-01-030', 'C3-01-031'), **{'if': 'ev_tibbo_advice'})),
   cmd('move', tgt('day', '今すぐ移動する（昼間）', 'Move now (daylight)', [{'heat': 15, 'reason': T('昼間に九龍を移動した', 'Moved across Kowloon in daylight')}, {'time': 60}, jump('c3_02_laichikok')], once=True, **{'if': 'ev_tibbo_advice'}),
     tgt('night', '夜を待って移動する', 'Wait for night, then move', [{'time': 60 * 9}, jump('c3_02_laichikok')], **{'if': 'ev_tibbo_advice'})),
  ], art='hk_nathan_rain', music='hk_city', ambience='hk_street', weather='rain'))

add(scene('c3_02_laichikok', ('ライチーコック', 'Lai Chi Kok'), ('6月10日〜', 'From June 10'), HKG, '2013-06-10T23:30:00+08:00',
  S('C3-02-001', 'C3-02-002', 'C3-02-003') + E('G9_HOSTS'),
  [cmd('look', tgt('room', '部屋', 'Room', S('C3-02-010', 'C3-02-011')),
     tgt('window', '窓（カーテンの隙間）', 'Window (gap in the curtains)', S('R2K-010', 'R2K-011'), once=True),
     tgt('paper', 'ディルニの新聞', "Dilini's newspaper", S('C3-02-050', 'C3-02-051', 'C3-02-052'), once=True)),
   cmd('ask', tgt('status', 'ラヴィンに：書類のこと', 'Ravin: your papers', S('C3-02-020', 'C3-02-021') + EVG('EV_HELPERS_STATUS'))),
   cmd('move', tgt('outside', '外の空気を吸いに出る', 'Step out for air', S('C3-02-040') + [{'heat': 20, 'reason': T('潜伏先から外出した', 'Went outside from the safe flat')}, {'inc': {'host_exposure': 1}}, {'if': {'flag': 'host_exposure', 'gte': 2}, 'then': [*FAIL('LOSS_ENDANGERED_HOSTS', 'FC-LOSS_ENDANGERED_HOSTS-1', HKG)]}])),
   cmd('call', tgt('ownphone', '自分の携帯でリンゼイに電話', 'Call Lindsay on my own phone', [{'prompt': T('リンゼイの番号を出した。発信する？', 'Lindsay’s number is on the screen. Call her?'), 'choice': [
       {'label': T('携帯をしまう', 'Put the phone away'), 'actions': []},
       {'label': T('発信する', 'Place the call'), 'actions': S('C3-02-045') + [*FAIL('LOSS_TRACED_PHONE', 'FC-LOSS_TRACED_PHONE-1', HKG)]}]}])),
   cmd('think', think_target('I_HOSTS_AT_RISK', ('C3-02-030',)),
     tgt('days', '数日を過ごす', 'Let a few days pass', [jump('c3_03_fight')], **{'if': 'inf_i_hosts_at_risk'})),
  ], music='hk_city', ambience='hk_flat'))

c3_gate = {'prompt': T('香港で戦うか、出るか', 'Fight in Hong Kong, or leave?'), 'choice': [
  {'label': T('香港の裁判で戦う', "Fight in Hong Kong's courts"), 'actions': [*FAIL('LOSS_EXTRADITED', 'FC-LOSS_EXTRADITED-1', HKG)]},
  {'label': T('中国本土に保護を求める', 'Ask Beijing for protection'), 'actions': [*FAIL('LOSS_COMPROMISED_CHINA', 'FC-LOSS_COMPROMISED_CHINA-1', HKG)]},
  {'label': T('今のうちに香港を出る方法を探す', 'Find a way out of Hong Kong while I can'), 'actions': [{'set': {'leaving': True}}] + S('R2K-020', 'R2K-021') + [jump('c3_04_shamshuipo')]}]}
add(scene('c3_03_fight', ('ライチーコック', 'Lai Chi Kok'), ('6月12日〜15日', 'June 12–15'), HKG, '2013-06-12T20:00:00+08:00',
  [],
  [cmd('look', tgt('paper', '新聞（6/12）', 'Newspaper (6/12)', S('C3-03-010', 'C3-03-011')),
     tgt('pundit', 'テレビの評論', 'TV commentary', S('C3-03-015', 'C3-03-016') + EVG('EV_SPY_NARRATIVE')),
     tgt('news', 'ニュース（6/14〜15）', 'News (6/14–15)', [{'clockTo': '2013-06-14T20:00:00+08:00', 'noFade': True}] + S('C3-03-020') + EVG('EV_UK_AIRLINE_ALERT'), **{'if': '!ev_uk_airline_alert'})),
   cmd('ask', tgt('court', 'ティボに：裁判で戦ったら？', 'Tibbo: what if I fight in court?', S('C3-03-030', 'C3-03-031')),
     tgt('carry', '夜、弁護士と話す：持ち物のこと', 'Night talk with the lawyers: what I’m carrying', S('C3-03-050', 'C3-03-051') + EVG('EV_CARRY_RISK'))),
   cmd('think', think_target('I_NO_LEVERAGE', ('C3-06-030',)), think_target('I_EXIT_WINDOW', ('C3-03-040',))), cmd('decide', tgt('decide', '決める', 'Decide', E('G8_HK_STRATEGY') + [c3_gate], **{'if': 'ev_tibbo_advice'})),
  ], music='hk_city', ambience='hk_flat'))

add(scene('c3_04_shamshuipo', ('深水埗', 'Sham Shui Po'), ('6月17日ごろ', 'Around June 17'), HKG, '2013-06-17T01:00:00+08:00',
  S('C3-04-001', 'C3-04-002'),
  [cmd('talk', tgt('maricel', 'マリセル', 'Maricel', S('C3-04-010', 'C3-04-011', 'C3-04-012', 'C3-04-013')),
     tgt('child', '子ども', 'The child', S('C3-04-020', 'C3-04-021', 'C3-04-022') + [{'set': {'played_cube': True}}], once=True)),
   cmd('look', tgt('street', '窓の外', 'Out the window', S('R2K-025'), once=True)),
   cmd('move', tgt('outside', '外の空気を吸いに出る', 'Step out for air', [{'heat': 20, 'reason': T('潜伏先から外出した', 'Went outside from the safe flat')}, {'inc': {'host_exposure': 1}}, {'if': {'flag': 'host_exposure', 'gte': 2}, 'then': [*FAIL('LOSS_ENDANGERED_HOSTS', 'FC-LOSS_ENDANGERED_HOSTS-2', HKG)]}])),
   cmd('think', tgt('days', '数日を過ごす', 'Let a few days pass', [
       {'sfx': 'footsteps'}, *S('HK8-01', 'HK8-02', 'HK8-03'), {'pause': 1200},
       *S('HK8-04'), {'if': 'played_cube', 'then': S('HK8-05'), 'else': S('HK8-06')},
       jump('c3_05_paperwork')])),
  ], music='hk_city', ambience='hk_flat'))

add(scene('c3_05_paperwork', ('深水埗', 'Sham Shui Po'), ('6月19日〜20日', 'June 19–20'), HKG, '2013-06-19T20:00:00+08:00',
  S('R4N-003', 'C3-05-050') + [{'set': {'met_harrison': True}}],
  [cmd('ask', tgt('request', 'ティボに：米国の要請書', "Tibbo: the US request", S('C3-05-013'))),
   cmd('look', tgt('news', 'ニュース（6/19）', 'News (6/19)', S('C3-05-020', 'C3-05-021')),
     tgt('iceland', 'ニュース（6/20）', 'News (6/20)', [{'clockTo': '2013-06-20T10:00:00+08:00'}] + S('C3-05-070', 'C3-05-071', 'C3-05-072') + EVG('EV_ICELAND_JET'), **{'if': '!ev_iceland_jet'})),
   cmd('talk', tgt('ho', 'ホー議員', 'Albert Ho', S('C3-05-030')),
     tgt('intermediary', '仲介者の伝言（6/20 夕方）', "The intermediary's message (June 20 evening)", [{'clockTo': '2013-06-20T18:00:00+08:00'}] + S('C3-05-040', 'C3-05-041') + EVG('EV_INTERMEDIARY_MESSAGE'), **{'if': '!ev_intermediary_message'}),
     tgt('harrison', 'サラ・ハリソンからの連絡', 'Message from Sarah Harrison', S('C3-05-051', 'C3-05-052') + [{'set': {'talked_harrison': True}}], after='met_harrison', **{'if': {'all': ['met_harrison', '!talked_harrison']}})),
   cmd('think', think_target('I_EXIT_WINDOW', ('C3-05-060',)),
     tgt('move', '6月21日へ', 'On to June 21', S('R2K-030', 'R2K-031') + [jump('c3_06_thirty')], **{'if': {'all': ['talked_harrison', 'ev_intermediary_message']}})),
  ], music='hk_city', ambience='hk_flat'))

route_gate = {'prompt': T('どの経路で出るか', 'Which route out?'), 'choice': [
  {'label': T('欧州経由でアイスランドへ', 'Via Europe to Iceland'), 'actions': [*FAIL('LOSS_ARRESTED_ROUTE', 'FC-LOSS_ARRESTED_ROUTE-1', HKG)]},
  {'label': T('中東・欧州の乗り継ぎで中南米へ', 'Gulf/Europe hubs to Latin America'), 'actions': [*FAIL('LOSS_ARRESTED_ROUTE', 'FC-LOSS_ARRESTED_ROUTE-2', HKG)]},
  {'label': T('モスクワへ飛び、ハバナ経由でキトを目指す', 'Fly to Moscow, then try to reach Quito via Havana'), 'actions': [{'set': {'route_ok': True}}]}]}

# Disposal (R2-13, spec §6). The method is never shown. carry_nothing / handover_all only if all three are right.
KEEP_DOCS = [{'set': {'carrying_documents': True}}, {'inc': {'disclosure': -10}}]
DISPOSE = S('R2Z-001', 'R2Z-002') + E('G10_DOCUMENTS') + [
  {'prompt': T('記憶カードをどうする？', 'The memory cards?'), 'choice': [
     {'label': T('記者に渡ったことを確かめ、二度と読めない状態にする', 'Confirm the journalists have it all, then make them unreadable'), 'actions': S('C3-06-021')},
     {'label': T('暗号化して、一枚だけ残す', 'Encrypt one and keep it'), 'actions': S('R2Z-003') + KEEP_DOCS},
     {'label': T('全部持っていく', 'Take them all'), 'actions': S('R2Z-003') + KEEP_DOCS}]},
  {'prompt': T('ノートPCは？', 'The laptop?'), 'choice': [
     {'label': T('中を空にして持っていく', 'Wipe it and take it'), 'actions': S('R2Z-004')},
     {'label': T('そのまま持っていく', 'Take it as it is'), 'actions': KEEP_DOCS},
     {'label': T('この部屋に置いていく', 'Leave it in this flat'), 'actions': S('R2Z-005') + [{'heat': 15, 'reason': T('ノートPCを潜伏先に残した', 'Left the laptop at the safe flat'), 'set': {'hs_left': True}}, {'inc': {'host_exposure': 1}}]}]},
  {'prompt': T('誰が、いつ済ませる？', 'Who does it, and when?'), 'choice': [
     {'label': T('自分で、今夜のうちに', 'I will, tonight'), 'actions': []},
     {'label': T('部屋の主に頼む', 'Ask the man who owns the flat'), 'actions': S('R2Z-006') + [{'inc': {'disclosure': -5}}, pursuit(10, '他人を巻き込んだ', 'Pulled someone else in')]},
     {'label': T('弁護士に預ける', 'Give it to the lawyers'), 'actions': S('R2Z-006') + [{'inc': {'disclosure': -5}}, pursuit(10, '他人を巻き込んだ', 'Pulled someone else in')]}]},
  {'if': '!carrying_documents', 'then': S('C3-06-020', 'R2Z-010') + [{'set': {'handover_all': True, 'carry_nothing': True}}]},
  {'set': {'docs_decided': True}}]
add(scene('c3_06_thirty', ('ケネディタウン', 'Kennedy Town'), ('6月21日（金）夜〜22日（土）', 'Fri, June 21 night – Sat, June 22'), HKG, '2013-06-21T20:00:00+08:00',
  S('C3-06-001', 'C3-06-001b', 'C3-06-002', 'R3N-001') + [pursuit(10, '米国が訴追し、身柄の拘束を求めた', 'The US filed charges and asked for my arrest')],
  [cmd('ask', tgt('passport', 'ティボに：旅券は？', 'Tibbo: the passport?', S('C3-06-005') + EVG('EV_PASSPORT_WARNING'), **{'if': 'ev_provisional_arrest'})),
   cmd('look', tgt('news', 'ニュース（6/22 朝）', 'News (June 22 morning)', [{'time': 60 * 12}] + S('C3-06-010', 'C3-06-011', 'C3-03-021') + EVG('EV_PROVISIONAL_ARREST'), once=True)),
   cmd('talk', tgt('harrison', 'ハリソンからの連絡（6/22）', 'Message from Harrison (June 22)', S('C3-06-050') + [say('旅程案も届いた。香港からモスクワへ。そこからハバナへ、さらにキトへ。後半の便に乗れる保証はない。', 'An itinerary, too. Hong Kong to Moscow, then Havana and Quito. No guarantee I can make those onward flights.')] + EVG('EV_LAISSEZ_PASSER', 'EV_HARRISON_ROUTE'), once=True, **{'if': 'ev_provisional_arrest'})),
   cmd('think', think_target('I_SECOND_DOCUMENT', ('C3-06-006',)), think_target('I_AIRSPACE', ('C3-06-007',)), think_target('I_NO_LEVERAGE', ('C3-06-030',))),
   cmd('use', tgt('laptop', '持ち物を処分する（6/22 夜）', 'Deal with what I’m carrying (June 22, night)', DISPOSE, **{'if': {'all': ['!docs_decided', 'ev_provisional_arrest']}}),
     tgt('map', '経路のメモ', 'Route sketch', E('G11_EXIT_ROUTE') + [route_gate], **{'if': {'all': ['!route_ok', 'ev_harrison_route']}})),
   cmd('move', tgt('airport', '夜明け前、空港へ', 'Before dawn: to the airport', S('C3-06-040', 'R2A-001', 'R6-CAR-01', 'R6-CAR-02') + [jump('c3_07_airport')], **{'if': {'all': ['route_ok', 'docs_decided']}})),
  ], music='hk_city', ambience='hk_flat'))

# The counter (R2-14, spec §7). Same layout in Hong Kong and Moscow; only the outcome differs.
def counter_show(ok_lines, other_lines, only_lines, leave_lines):
    return {'prompt': T('何を出す？', 'What to hand over?'), 'ui': 'counter', 'choice': [
        {'label': T('米国の旅券', 'My US passport'), 'actions': ok_lines},
        {'label': T('旅券と、エクアドルの渡航証', 'The passport and the Ecuadorian safe-conduct'), 'actions': other_lines},
        {'label': T('渡航証だけ', 'Only the safe-conduct'), 'actions': only_lines},
        {'label': T('列を離れる', 'Step out of the line'), 'actions': leave_lines}]}
def beats(lines, ask, leave, end):
    """three beats of waiting; each beat offers the same three behaviours"""
    acts = end
    for ln in reversed(lines):
        acts = S(ln) + [{'prompt': T('どうする？', 'What to do?'), 'ui': 'counter', 'choice': [
            {'label': T('黙って待つ', 'Wait in silence'), 'actions': S('R2A-021') + acts},
            {'label': T('「何か問題が？」と聞く', 'Ask, "Is there a problem?"'), 'actions': ask + acts},
            {'label': T('列を離れる', 'Step out of the line'), 'actions': leave}]}]
    return acts

HKG_BEATS = beats(['R2A-020', 'R2A-022', 'R2A-023'],
    S('R2A-024') + [{'heat': 5, 'reason': T('カウンターで係員に話しかけた', 'Spoke up at the counter'), 'set': {'hs_counter': True}}],
    S('R2A-025') + [*FAIL('LOSS_EXTRADITED', 'FC-LOSS_EXTRADITED-2', HKG)],
    S('C3-07-011') + [{'set': {'boarding': True}}, {'sting': 'relief'}] + S('R2A-030'))
# Keep the flight on the window view until the transfer scene actually starts.
SU213 = board_flight('cruise') + [ *S('R6-AIR-01', 'R6-AIR-02', 'R6-AIR-03'),
    {'pause': 800},
    {'prompt': T('男がまだ、こちらを向いている。', 'He’s still turned my way.'), 'travelView': 'cruise', 'choice': [
        {'label': T('窓の反射に目を凝らす', 'Watch his reflection in the window'), 'actions': S('R6-AIR-04', 'R6-AIR-05')},
        {'label': T('眠ったふりをする', 'Pretend to sleep'), 'actions': [
            {'sfx': 'footsteps'}, *S('R6-AIR-06'), {'pause': 950}, {'sfx': 'ice'}, *S('R6-AIR-07')]}]},
    *S('R6-AIR-08', 'R6-AIR-09'), {'pause': 850}, *S('C3-07-090'),
    {'set': {'flew_su213': True}}, *FLIGHT_BLACKOUT, jump('c4_01_transfer')]

add(scene('c3_07_airport', ('香港国際空港', 'Hong Kong Intl. Airport'), ('6月23日（日）　小雨', 'Sun, June 23 — light rain'), HKG, '2013-06-23T09:50:00+08:00',
  [{'bgm': None}] + S('C3-07-001', 'C3-07-002', 'R2A-002'),
  [cmd('look', tgt('hall', 'ロビー', 'Hall', S('C3-07-020'))),
   cmd('show', tgt('passport', 'カウンター', 'The counter', S('R2A-003') + [{'sfx': 'heartbeat'}, counter_show(S('C3-07-010') + HKG_BEATS,
        S('R2A-010') + [{'heat': 15, 'reason': T('有効な旅券があるのに別の書類を見せた', 'Showed another document while your passport was still valid')}, {'time': 15}] + HKG_BEATS,
        S('R2A-010') + [{'heat': 15, 'reason': T('有効な旅券があるのに別の書類を見せた', 'Showed another document while your passport was still valid')}, {'time': 15}] + HKG_BEATS,
        S('R2A-025') + [*FAIL('LOSS_EXTRADITED', 'FC-LOSS_EXTRADITED-3', HKG)])], **{'if': '!boarding'})),
   cmd('think', tgt('wait', 'もう一日、様子を見る', 'Wait one more day', [*FAIL('LOSS_EXTRADITED_LATE', 'FC-LOSS_EXTRADITED_LATE-1', HKG)], **{'if': '!boarding'})),
   cmd('move', tgt('board', 'SU213便に搭乗', 'Board SU213', SU213, **{'if': 'boarding'})),
  ], art='hk_airport_counter', music='silence', ambience='airport', weather='rain'))

# =========================== CHAPTER 4 (R2): THE MIRROR, THE LOUNGE ===========================
SVO_END = S('R2M-030') + [{'set': {'svo_done': True}}] + S('R2M-031')
SVO_BEATS = beats(['R2A-020', 'R2A-022', 'R2A-023'], S('R2M-021') + [{'heat': 3, 'reason': T('係員に食い下がった', 'Pressed the agent')}], S('R2M-020') + [{'heat': 5, 'reason': T('乗り継ぎエリアで列を離れ、警備の目を引いた', 'Left the line in the transit area and drew security')}] + SVO_END, SVO_END)
revoked = [{'if': '!ev_passport_revoked', 'then': [pursuit(10, '旅券が無効にされた', 'Passport was revoked')]}] + EVG('EV_PASSPORT_REVOKED')
add(scene('c4_01_transfer', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('ターミナルF　6月23日', 'Terminal F — June 23'), MOW, '2013-06-23T17:10:00+04:00',
  S('C4-000', 'C4-01-001') + [{'if': 'flew_su213', 'then': S('R6-AIR-10', 'R6-AIR-11', 'R6-AIR-12')}] + S('C4-01-002', 'R2M-001'),
  [cmd('show', tgt('passport', 'カウンター', 'The counter', [{'sfx': 'heartbeat'}, counter_show(S('C4-01-010', 'C4-01-011') + revoked + SVO_BEATS,
        S('R2M-010', 'C4-01-010', 'C4-01-020', 'C4-01-021') + revoked + SVO_BEATS,
        S('C4-01-020', 'C4-01-021') + [{'heat': 5, 'reason': T('旅券を出さず、通らない書類だけを見せた', 'Showed only a paper that is not accepted here')}] + S('R2M-010', 'C4-01-010') + revoked + SVO_BEATS,
        S('R2M-020') + [{'heat': 5, 'reason': T('乗り継ぎエリアで列を離れ、警備の目を引いた', 'Left the line in the transit area and drew security')}] + revoked + SVO_END)], **{'if': '!svo_done'})),
   cmd('move', tgt('next', '男たちについていく', 'Follow the men', [jump('c4_02_suits')], **{'if': 'svo_done'})),
  ], art='ru_svo_terminal_f', music='silence', ambience='airport'))

# Climax 4: build-up (the corridor, silence), the offer, a quiet beat after the refusal.
add(scene('c4_02_suits', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('旅券審査の奥の部屋', 'Room behind passport control'), MOW, '2013-06-23T19:00:00+04:00',
  [{'bgm': None}] + S('R2M-040', 'C4-02-001', 'C4-02-002') + [
    say('私たちが上に話を通せば、今夜の宿くらいは用意できます。代わりに、まだ新聞に出ていない資料を一つ。', 'We could put in a word upstairs and get you a room tonight. In return, one file that hasn’t hit the papers.', 'suits'),
    say('米国が我々の何を探っているのか、分かれば手が打てる。私も、手ぶらで上司のところへは行けません。', 'If we know what the Americans are looking into here, we can act first. And I can’t go to my boss empty-handed.', 'suits')] + EVG('EV_LOUNGE_OFFER') + [{'if': 'carrying_documents', 'then': S('C4-02-020') + [*FAIL('LOSS_COMPROMISED', 'FC-LOSS_COMPROMISED-1', MOW)]}] + S('R2M-041'),
  [cmd('think', think_target('I_NO_LEVERAGE', ('C3-06-030',))),
   cmd('talk', tgt('answer', '答える', 'Answer', E('G11b_LOUNGE') + [{'prompt': T('申し出にどう答える？', 'How to answer the offer?'), 'choice': [
     {'label': T('申し出を受ける', 'Accept the offer'), 'actions': [*FAIL('LOSS_COMPROMISED', 'FC-LOSS_COMPROMISED-2', MOW)]},
     {'label': T('資料を持っているふりをして交渉する', 'Bluff that I still hold the files'), 'actions': [
       say('資料ならあります。ここを出してくれたら、渡します。', 'I have files. Get me out of here and I’ll hand them over.', 'ed'),
       say('では一枚だけ、今ここで。表紙で結構です。', 'Show me one now, then. Just the cover will do.', 'suits'),
       say('沈黙。男は手帳に「保護と引き換えに資料の提供を申し出る」と書き、席を立った。', 'Silence. He writes “Offered files in exchange for protection” and stands up.'),
       *FAIL('LOSS_COMPROMISED', 'FC-LOSS_COMPROMISED-3', MOW)]},
     {'label': T('何も持っていない、と告げて断る', 'Tell them I have nothing to offer'), 'actions': S('C4-02-010', 'C4-02-011', 'C4-02-012') + [{'sting': 'decision'}] + S('R2M-050', 'R2M-051') + [{'set': {'refused': True}}]}]}], **{'if': '!refused'})),
   cmd('move', tgt('next', '翌日、ハバナ行きの搭乗時刻', 'Next day: the Havana flight boards', [jump('c4_03_seat')], **{'if': 'refused'})),
  ], art='ru_svo_terminal_f', music='transit', ambience='airport'))

add(scene('c4_03_seat', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('6月24日 14:05　SU150便', 'June 24, 14:05 — SU150'), MOW, '2013-06-24T13:30:00+04:00',
  S('C4-03-001'),
  [cmd('look', tgt('tv', 'テレビ', 'TV', S('C4-03-010', 'C4-03-011', 'C4-03-012') + EVG('EV_HAVANA_SEAT'))),
   cmd('think', think_target('I_PAPERLESS', ('C4-03-040',))),
   cmd('move', tgt('gate', 'SU150の搭乗口へ向かう', 'Head for the SU150 gate', E('G12a_HAVANA') + S('C4-03-020') + [*FAIL('LOSS_ARRESTED_GATE', 'FC-LOSS_ARRESTED_GATE-1', MOW)]),
     # blind-02 N4: staying is always a choice, whatever the player watched first.
     tgt('stay', '乗り継ぎエリアに留まる', 'Stay in the transit area', EVG('EV_HAVANA_SEAT') + [jump('c4_04_nowhere')])),
  ], art='ru_svo_terminal_f', music='transit', ambience='airport'))

# R3-27: 39 days in the transit zone. Each day: the news (required), then stay put. The offer keeps coming back.
TRADE = lambda n: tgt('trade', 'ロシア側に何かを差し出して、ここから出してもらう', 'Offer Russia something to get out of here', [*FAIL('LOSS_COMPROMISED', 'FC-LOSS_COMPROMISED-4', MOW)])
# D-033. Keep the old stage counters so a save made in the TV loop can continue.
def sv(*nums):
    return S(*(f'SV-{n:02}' for n in nums))

def moscow(day, hour=12):
    return {'dayBreak': True, 'clockTo': f'2013-{day}T{hour:02}:00:00+04:00'}

def transit_step(stage, n, day, hour):
    return [safe(1, '取引に応じずに過ごした', 'Held out without making a deal'),
            {'set': {stage: n}}, moscow(day, hour)]

def during(stage, n):
    return {'if': {'flag': stage, 'eq': n}}

add(scene('c4_04_nowhere', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('乗り継ぎ区域の一室', 'Room in transit'), MOW, '2013-06-25T12:00:00+04:00',
  S('C4-04-001', 'C4-04-002') + EVG('EV_TRANSIT_ZONE') + sv(1, 2) + S('C4-04-010') + [{'set': {'stall': 0}}],
  [cmd('look',
     tgt('james', '香港政府の説明を見る', 'Watch the Hong Kong statement', S('C4-03-030', 'C4-03-031') + EVG('EV_JAMES_ERROR'), once=True, **{'if': '!ev_james_error'}),
     tgt('around', 'ドアの外の様子', 'Beyond the door', S('R3M-013', 'R3M-020') + EVG('EV_TRANSIT_ZONE'), once=True),
     tgt('paper', '渡航証の効力を確かめる', 'Check whether the travel document still holds',
         S('C4-04-020', 'C4-04-021') + EVG('EV_SAFE_CONDUCT_VOID') + transit_step('stall', 3, '07-01', 20) + sv(14), **during('stall', 2)),
     tgt('tv', 'プーチンの会見', 'Putin’s press conference',
         S('C4-04-030', 'C4-04-031') + EVG('EV_PUTIN_CONDITION') + [{'set': {'tv3': True}}], once=True,
         **{'if': {'all': [{'flag': 'stall', 'gte': 3}, '!tv3']}})),
   cmd('use', tgt('bag', '鞄を開ける', 'Open my bag', sv(3) + [
       {'prompt': T('今夜の着替えを取り出した。', 'I take out a change of clothes.'), 'choice': [
          {'label': T('明日の出発に備えて荷物をまとめておく', 'Keep everything packed for departure tomorrow'),
           'actions': sv(4) + [{'set': {'packed_daily': True}}]},
          {'label': T('洗面台を借りて、シャツを洗う', 'Take a turn at the sink and wash a shirt'),
           'actions': sv(5) + [{'set': {'shirt_hung': True}}]}]}] +
       transit_step('stall', 1, '06-27', 19) + sv(6, 7, 8), **during('stall', 0))),
   cmd('use', tgt('food', '財布を持って二人分の夕食を買いに行く', 'Take my wallet and buy dinner for two',
       [{'if': 'packed_daily', 'then': sv(9), 'else': sv(10)}, {'sfx': 'door'}] + sv(11, 12) +
       [{'set': {'receipts': True}}] + S('C4-04-011') + transit_step('stall', 2, '06-30', 18) + sv(13), **during('stall', 1))),
   cmd('think', tgt('next', '返事の来ない国にもう一度手紙を書く', 'Write again to countries that haven’t replied',
         [jump('c4_05_morales')], **{'if': 'ev_asylum_replies'})),
   cmd('talk', tgt('harrison', 'サラと申請先のリストを見直す', 'Go over the asylum list with Sarah',
       [moscow('07-02', 9)] + sv(15) + S('C4-04-040', 'C4-04-041', 'C4-04-042') + EVG('EV_ASYLUM_REPLIES'), once=True, **{'if': 'tv3'}),
     TRADE(4)),
  ], art='ru_svo_room', music='transit', ambience='airport'))

add(scene('c4_05_morales', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('乗り継ぎ区域の一室', 'Room in transit'), MOW, '2013-07-03T10:00:00+04:00',
  [{'set': {'stall2': 0}}] + sv(16) + S('C4-05-010', 'C4-05-011', 'C4-05-012') + EVG('EV_MORALES_NEWS'),
  [cmd('look', tgt('map', '機内誌の路線図を広げる', 'Unfold the route map in the in-flight magazine',
       S('C4-05-013') + EVG('EV_MORALES_NEWS', 'EV_ROUTE_MAP') + transit_step('stall2', 1, '07-07', 19) + sv(17, 18), **during('stall2', 0)),
     tgt('routes', '三つの国までの経路をたどる', 'Trace routes to the three countries',
       sv(19, 20) + [{'set': {'stall2': 2}}], **during('stall2', 1))),
   cmd('use', tgt('film', 'ノートPCで映画を観る', 'Watch a film on the laptop',
       [{'sfx': 'footsteps'}] + sv(21) + [{'pause': 950},
         {'prompt': T('画面の中で、男が口を開けたまま止まっている。', 'On the frozen screen, a man’s mouth hangs open.'), 'choice': [
          {'label': T('もう少し耳を澄ます', 'Listen a little longer'), 'actions': sv(22, 23)},
          {'label': T('再生ボタンを押す', 'Press play'), 'actions': sv(24)}]}] +
       transit_step('stall2', 3, '07-11', 19) + [{'set': {'shirt_hung': True}}] + sv(25), **during('stall2', 2))),
   cmd('talk', tgt('harrison', 'サラの画面をのぞく', 'See what Sarah has on screen',
       S('R3M-042') + sv(26) + [{'set': {'meeting_ready': True}}], once=True, **{'if': {'flag': 'stall2', 'gte': 3}}), TRADE(5)),
   cmd('think', tgt('next', '襟のあるシャツを着て、会合へ', 'Put on the collared shirt and go to the meeting',
       [jump('c4_06_meeting')], **{'if': 'meeting_ready'})),
  ], art='ru_svo_room', music='transit', ambience='airport'))

final_gate = {'prompt': T('トランジットからどう出るか', 'How to leave the transit zone?'), 'choice': [
  {'label': T('友好国の大統領機に乗せてもらう', "Ride a friendly president's jet"), 'actions': [{'if': {'all': ['handover_all', {'flag': 'disclosure', 'gte': 10}]}, 'then': [{'prompt': T('（IF分岐・史実ではない）最後まで賭ける？', '(What-if, not history) Go all in?'), 'choice': [
       {'label': T('賭ける', 'Go'), 'actions': [{'ending': 'END_LATAM'}]}, {'label': T('やめる', 'Stop'), 'actions': []}]}], 'else': [*FAIL('LOSS_INTERCEPTED', 'FC-LOSS_INTERCEPTED-1', MOW)]}]},
  {'label': T('情報と引き換えに、ロシアの保護を求める', 'Ask Russia for protection in exchange for information'), 'actions': [*FAIL('LOSS_COMPROMISED', 'FC-LOSS_COMPROMISED-5', MOW)]},
  {'label': T('ロシアの条件を受け入れ、中南米へ渡れるまで一時庇護を求める', 'Accept Russia’s condition and seek temporary asylum until I can reach Latin America'), 'actions':
     S('C4-06-009', 'C4-06-010', 'C4-06-010b', 'RU8-03') + [moscow('07-16')] + S('C4-06-011') + [jump('c4_06b_holder')]}]}
add(scene('c4_06_meeting', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('7月12日 17:00', 'July 12, 17:00'), MOW, '2013-07-12T17:00:00+04:00',
  S('C4-06-001', 'RU8-01', 'RU8-02'),
  [cmd('think', think_target('I_TRANSIT_TRAP', ('C4-05-020',)), tgt('decide', '決める', 'Decide', E('G12b_ASYLUM') + [final_gate])),
  ], art='ru_svo_terminal_f', music='transit', ambience='airport'))

add(scene('c4_06b_holder', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('7月24日〜26日', 'July 24–26'), MOW, '2013-07-24T12:00:00+04:00',
  sv(27) + [{'if': 'packed_daily', 'then': sv(28), 'else': sv(29)}, {'sfx': 'knock'}, {'pause': 800}] + sv(30),
  [cmd('ask', tgt('papers', 'クチェレナに書類のことを聞く', 'Ask Kucherena for the papers',
       sv(31, 32, 33) + S('C4-06-012', 'C4-06-013') + [{'set': {'books_here': True}}], once=True, **{'if': '!ev_holder_letter'})),
   cmd('look', tgt('book', '差し入れの本を開く', 'Open one of the books', [
       {'prompt': T('どちらから読もう。', 'Which shall I read first?'), 'choice': [
          {'label': T('ドストエフスキー『罪と罰』', 'Dostoevsky’s Crime and Punishment'), 'actions': sv(34) + [{'set': {'novel': True}}]},
          {'label': T('チェーホフの短編集', 'Chekhov’s short stories'), 'actions': sv(35)}]},
       {'set': {'reading': True}}, moscow('07-26')] + sv(36), once=True, **{'if': 'books_here'}),
     tgt('tv', '米司法長官の書簡についての報道', 'Report on the Attorney General’s letter', S('C4-06-020', 'R4N-005', 'C4-06-021') + EVG('EV_HOLDER_LETTER'), once=True, **{'if': 'reading'})),
   cmd('think', think_target('I_NO_FAIR_TRIAL', ('C4-06-022', 'C4-06-023')),
     tgt('decide', '書簡に答える', 'Answer the letter', E('G12c_HOLDER') + [{'prompt': T('司法長官の書簡：死刑も拷問もない。米国直行の片道旅券', "The Attorney General's letter: no death penalty, no torture, a one-way passport home"), 'choice': [
        {'label': T('受け入れて帰国する', 'Accept and fly home'), 'actions': [*FAIL('LOSS_ARRESTED_HOLDER', 'FC-LOSS_ARRESTED_HOLDER-1', MOW)]},
        {'label': T('断り、庇護の決定を待つ', 'Decline; wait for the asylum decision'), 'actions': [moscow('08-01', 14), {'sfx': 'knock'}, {'pause': 800}] + sv(37, 40) + S('C4-07-001') + sv(42, 41, 43) + [jump('c4_07_outside')]}]}], **{'if': 'ev_holder_letter'})),
  ], art='ru_svo_room', music='transit', ambience='airport'))

add(scene('c4_07_outside', ('シェレメチェボ空港', 'Sheremetyevo Airport'), ('8月1日（木）午後', 'Thu, Aug 1, afternoon'), MOW, '2013-08-01T14:30:00+04:00',
  [{'if': 'reading', 'then': [{'if': 'novel', 'then': sv(38), 'else': sv(39)}]}] + S('C4-07-002') + [{'view': 'summerTaxi'}] + S('C4-07-003', 'C4-07-003b', 'C4-07-004') + [FADE, PAUSE, {'if': {'all': ['handover_all', 'revealed', {'flag': 'disclosure', 'gte': 10}, {'flag': 'trace', 'lt': 40}]}, 'then': [{'ending': 'END_TRUE'}], 'else': [{'ending': 'END_PUB'}]}],
  [], art='ru_svo_terminal_f', music='ending_escape', ambience='airport'))

# Hub tasks jump the calendar: stamp the new date so the player sees time pass (blind-02 N8).
def stamp_dates(node):
    from zoneinfo import ZoneInfo
    if isinstance(node, dict):
        for v in node.values(): stamp_dates(v)
    elif isinstance(node, list):
        i = 0
        while i < len(node):
            stamp_dates(node[i])
            x = node[i]
            if isinstance(x, dict) and 'clockTo' in x and not x.get('_stamped'):
                d = datetime.fromisoformat(x['clockTo']).astimezone(ZoneInfo(HNL))
                node[i] = {'if': {'time': {'lt': x['clockTo']}}, 'then': [x, {'say': T(f'―― {d.year}年{d.month}月{d.day}日 ――', '— ' + d.strftime('%B ') + str(d.day) + ', ' + str(d.year) + ' —')}]}
            i += 1
for k, v in scenes.items():
    if k.startswith('h_'): stamp_dates(v['commands'])

# Think before acting (Laiken 2026-12-17, D-012 ⑤): each decision unlocks only after the reasoning behind it.
THINK_FIRST = {('h_home', 'mb_ogc'): 'ogc_idea', ('h_home', 'mb4'): 'inf_i_let_journalists_judge', ('h_home', 'mb5'): 'inf_i_carry_before_leave',
  ('h_home', 'mb8'): 'inf_i_hk_buys_time', ('h_home', 'mb7'): 'inf_i_true_cover', ('h_home', 'mb9'): 'inf_i_ignorance_protects',
  ('c2_01_room', 'post'): 'inf_i_publish_on_time', ('c3_03_fight', 'decide'): 'inf_i_exit_window',
  ('c4_02_suits', 'answer'): 'inf_i_no_leverage', ('c3_06_thirty', 'laptop'): 'inf_i_no_leverage', ('c3_06_thirty', 'map'): 'inf_i_airspace',
  ('c2_03_rules', 'phones'): 'inf_i_phones_are_mics', ('c2_03_rules', 'laptop'): 'inf_i_room_is_watched', ('c4_06_meeting', 'decide'): 'inf_i_transit_trap', ('c4_06b_holder', 'decide'): 'inf_i_no_fair_trial'}
THINK_FIRST[('c4_03_seat', 'stay')] = 'inf_i_paperless'   # R3-25: the route question comes the day after the lounge, not in it
fail_scenes()
def AND(a, b): return b if not a else (a if not b else {'all': [a, b]})
def tgts(sid, verb=None): return [t for c in scenes[sid]['commands'] if verb is None or c['verb'] == verb for t in c['targets']]

# The last file triggers the memory regardless of reading order.
for file in tgts('pr_01_tunnel', 'look'):
    if file['id'] in ('calls', 'prism', 'xks'):
        file['actions'].append({'if': pillars, 'then': S('R2P-040', 'FB-Y-001', 'FB-Y-002', 'FB-Y-003', 'FB-Y-004') + [
            say('（待てよ。いま僕がこの三つを開いたことも、記録に残っているはずだ）', '(Wait. There should be a record of me opening those three files, too.)', 'ed_inner')]})

ORIG_IF = {}
for (sid, tid), need in THINK_FIRST.items():
    t = [t for t in tgts(sid) if t['id'] == tid]
    assert len(t) == 1, (sid, tid)
    ORIG_IF[(sid, tid)] = t[0].get('if')
    t[0]['if'] = AND(t[0].get('if'), need)

# R3-05: a question shows only while the action it answers is selectable (05 spec "relevant_if").
RELEVANT = {('h_home', 'i_crypto_required'): {'all': ['!x1_sent', 'chose_journalist']}, ('h_home', 'i_network_is_evidence'): {'all': ['!x1_sent', 'chose_journalist']},
  ('h_home', 'legal'): '!mb4',
  ('c2_07_reveal', 'i_reveal_on_own_terms'): 'slept',
  ('h_home', 'i_poitras_safe'): {'all': ['x2_got', '!x3_sent']}, ('h_home', 'i_verify_then_send'): {'all': ['x4_got', '!x5_sent']},
  ('h_home', 'i_internal_futile'): {'all': ['ogc_idea', '!ogc_asked', '!ogc_skip', '!mb4']},
  ('h_home', 'i_publish_after_exit'): {'all': ['x6_got', '!x7_sent']}, ('h_home', 'i_where_first'): {'all': ['x6_got', '!x7_sent']},
  ('c4_03_seat', 'i_paperless'): 'ev_havana_seat'}
for (sid, tid), need in THINK_FIRST.items():
    if not need.startswith('inf_'): continue
    q = [t for t in tgts(sid, 'think') if t['id'] == need[4:]]
    if q and (sid, need[4:]) not in RELEVANT: RELEVANT[(sid, need[4:])] = ORIG_IF[(sid, tid)]
for (sid, qid), cond in RELEVANT.items():
    q = [t for t in tgts(sid, 'think') if t['id'] == qid]
    assert len(q) == 1, (sid, qid)
    q[0]['if'] = AND(q[0].get('if'), cond)

# R3-13: thinking never moves the player. A goto inside a think target becomes a separate Move.
def gotos(x, in_choice=False, out=None):
    out = [] if out is None else out
    if isinstance(x, dict):
        if 'goto' in x: out.append((x, in_choice))
        for k, v in x.items(): gotos(v, in_choice or k == 'choice', out)
    elif isinstance(x, list):
        for v in x: gotos(v, in_choice, out)
    return out
RELOCATED = []
for sid, sc in list(scenes.items()):
    for c in sc['commands']:
        if c['verb'] != 'think': continue
        for t in list(c['targets']):
            g = [(d, ch) for d, ch in gotos(t['actions']) if not d['goto'].startswith('fa_') and scenes[d['goto']]['location'] != sc['location']]
            if not g: continue   # waiting in the same place may move the scene (and the date): that is not moving
            if any(not ch for d, ch in g):
                c['targets'].remove(t); sc['commands'].append(cmd('move', t)); RELOCATED.append((sid, t['id'], 'move:' + t['id']))
            else:
                for d, ch in g:
                    dest = d.pop('goto'); d['set'] = {**d.get('set', {}), 'go_' + t['id']: dest}
                    sub = scenes[dest]['location']
                    mv = tgt('go_' + t['id'], sub['ja'] + 'へ', 'To: ' + sub['en'], [jump(dest)], **{'if': {'flag': 'go_' + t['id'], 'eq': dest}})
                    if not any(x['id'] == mv['id'] and x['if'] == mv['if'] for x in tgts(sid, 'move')):
                        sc['commands'].append(cmd('move', mv)); RELOCATED.append((sid, t['id'], 'move:go_' + t['id']))

# R3-26: moving changes the place, never the date. A move to a later day needs a Wait first.
from zoneinfo import ZoneInfo
DAY_BREAKS = {
 'pr_01_tunnel': ('平静を装って、いつもの仕事を続ける', 'Keep working as if nothing has changed', '（今日も同じ端末に向かっている。昨日までただの数字だったものに、ひとりずつ顔が浮かぶ）', '(Back at the same terminal. Yesterday those were just numbers. Now I keep seeing faces.)'),
 'h_home': ('便りを待ちながら、いつもの日々を送る', 'Settle into the familiar routine and wait for word', '（朝はトンネルへ、夜はこの机へ。あの一通を送る前の僕には、もう戻れない）', '(The tunnel every morning, this desk every night. No going back to who I was before I hit Send.)'),
 'h_depart': ('夜が明けるのを待つ', 'Wait for dawn', '（もう朝だ。いつもなら、ここでコーヒーを淹れる）', '(Morning already. This is when I’d usually make coffee.)'),
 'c2_01_room': ('落ち着かない夜を過ごす', 'Spend a restless night', '（廊下の足音を数えているうちに、朝になった）', '(Counted footsteps in the hall until morning.)'),
 'c3_03_fight': ('知らせを待つ', 'Wait for news', '（何度も時計を見る。針は進むのに、僕はまだここにいる）', '(I keep checking the time. The hands move. I’m still here.)'),
 'c3_05_paperwork': ('書類の行方を気にしながら過ごす', 'Wait for word on the paperwork', '（今日も電話が鳴るたび、顔を上げてしまう）', '(Another day looking up every time a phone rings.)'),
 'c3_06_thirty': ('出発まで息をひそめる', 'Keep quiet until departure', '（ろくに眠れなかった。荷物は昨夜のままだ）', '(Barely slept. My bag is still where I left it last night.)'),
}
WAITS = []
for sid, sc in list(scenes.items()):
    if sid.startswith('fa_'): continue
    for t in tgts(sid, 'move'):
        dests = sorted({d['goto'] for d, ch in gotos(t['actions']) if not d['goto'].startswith('fa_')})
        if not dests: continue
        D = dests[0]; dsc = scenes[D]
        if 'clockAt' not in dsc or dsc['tz'] != sc['tz']: continue
        tz = ZoneInfo(sc['tz']); dl = CLOCK[D].astimezone(tz)
        if 'clockAt' in sc and CLOCK[sid].astimezone(tz).date() == dl.date(): continue
        if all(scenes[x]['location'] == sc['location'] for x in dests) and (sid, t['id']) != ('pr_01_tunnel', 'next'):   # same place, later: that is waiting, not moving
            for c in sc['commands']:
                if t in c['targets'] and c['verb'] == 'move': c['targets'].remove(t)
            sc['commands'].append(cmd('think', t)); WAITS.append((sid, t['id'], 'think')); continue
        if len(dests) > 1: print('R3-26: several destinations', sid, t['id'], dests)
        midnight = dl.replace(hour=0, minute=0, second=0).astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        label, english, thought, inner = DAY_BREAKS[sid]
        w = tgt('wait_' + t['id'], label, english, [{'clockTo': dsc['clockAt']},
              say(thought, inner, 'ed_inner')], **{'if': AND(t.get('if'), {'time': {'lt': midnight}})})
        t['if'] = AND(t.get('if'), {'time': {'gte': midnight}})
        sc['commands'].append(cmd('think', w)); WAITS.append((sid, t['id']))
# R4 (D-017 ③): 考える only produces a reason. Waiting and date jumps go to 待つ, commitments to 決める, checks to 調べる.
def has_key(x, keys):
    if isinstance(x, dict): return any(k in x for k in keys) or any(has_key(v, keys) for v in x.values())
    if isinstance(x, list): return any(has_key(v, keys) for v in x)
    return False
VERB_MOVES = []
for sid, sc in scenes.items():
    for c in [c for c in sc['commands'] if c['verb'] == 'think']:
        for t in list(c['targets']):
            if t['id'][:2] in ('i_', 'r_'): continue
            v = 'decide' if t['id'] in ('post', 'decide') else 'look' if t['id'] == 'check_keys' else 'wait' if t['id'].startswith('wait') or has_key(t['actions'], ['time', 'clockTo', 'goto']) else None
            if v:
                c['targets'].remove(t); sc['commands'].append(cmd(v, t)); VERB_MOVES.append(f'{sid}/{v}:{t["id"]}')
print('R4 verbs:', len(VERB_MOVES))
# D-017 ④: board task each Hawaii question serves (data for the checker and the engine)
BOARD_TAG = {'i_poitras_safe': 'MB1', 'i_crypto_required': 'MB2', 'i_network_is_evidence': 'MB2', 'check_keys': 'MB2', 'i_verify_then_send': 'MB2',
  'i_let_journalists_judge': 'MB4', 'legal': 'MB4', 'i_internal_futile': 'MB4', 'i_carry_before_leave': ['MB5', 'MB7'], 'i_publish_after_exit': 'MB6',
  'i_where_first': 'MB6', 'i_hk_buys_time': 'MB8', 'i_true_cover': 'MB7', 'i_ignorance_protects': 'MB9'}
BOARD_TAG.update({
 'article': 'MB1', 'home_line': 'MB2', 'wait_work': 'MB3', 'work': 'MB3',
 'cables': 'MB4', 'mb_ogc': 'MB4', 'no_ogc': 'MB4', 'mb4': 'MB4',
 'briefing': ['MB5', 'MB7'], 'mb5': 'MB5', 'withdraw': 'MB5',
 'news': ['MB6', 'MB8'], 'medical': 'MB7', 'mb7': 'MB7', 'dest': 'MB8', 'mb8': 'MB8',
 'lindsay': 'MB9', 'card': 'MB9', 'mb9': 'MB9', 'depart': 'departure',
 'wait': ['MB2', 'MB3', 'MB6'], 'wait_night': ['MB2', 'MB3', 'MB6'],
})
for t in tgts('h_home'):
    if t['id'].startswith('spot_'): t['board'] = ['MB1', 'MB2', 'MB3', 'MB6', 'MB8']
    elif t['id'] in BOARD_TAG: t['board'] = BOARD_TAG[t['id']]
# D-017: each prerequisite is data. `after` mirrors the target's own condition (the engine enforces `if`, the checker reads `after`).
for sid, sc in scenes.items():
    for t in tgts(sid):
        if t.get('if') and 'after' not in t: t['after'] = t['if']
print('R3-13 relocated:', RELOCATED)
print('R3-26 waits:', WAITS)

# R3-23: every Heat rise needs a visible cause right before it (a line, or the option/target the player just picked).
def heat_lint(x, where, ctx):
    if isinstance(x, list):
        for i, a in enumerate(x):
            if isinstance(a, dict) and isinstance(a.get('heat'), (int, float)) and a['heat'] > 0:
                ok = ctx in ('target', 'option') or any(isinstance(b, dict) and 'say' in b for b in x[:i])
                if not ok: print('R3-23: heat without a visible cause', where, a.get('reason', a.get('cause', {})).get('ja'))
            heat_lint(a, where, ctx)
    elif isinstance(x, dict):
        for k, v in x.items():
            heat_lint(v, where, {'actions': 'target' if 'label' in x and 'id' in x else 'option', 'onEnter': 'enter'}.get(k, ctx))
for sid, sc in scenes.items(): heat_lint(sc, sid, 'enter')

# Link each mistake to its later monologue, including branches that set hs_* directly.
def schedule_reflections(node):
    if isinstance(node, list):
        for item in node: schedule_reflections(item)
    elif isinstance(node, dict):
        if isinstance(node.get('heat'), int) and node['heat'] > 0:
            for flag in node.get('set', {}):
                if flag.startswith('hs_') and flag[3:] in HS:
                    node['deferHeat'] = flag[3:]
                    break
        for value in node.values(): schedule_reflections(value)

schedule_reflections(scenes)
merge(scenes)
for command in scenes['pr_01_tunnel']['commands']:
    if command['verb'] == 'wait':
        command['label'] = T('仕事に戻る', 'Back to work')

# =========================== ENDINGS ===========================
def E(type, tja, ten, xja, xen): return {'type': type, 'title': T(tja, ten), 'text': T(xja, xen)}
AFTER_JA = '\n\n【その後のエド ― 史実】\n2014年、ハワイに残してきたリンゼイと、モスクワで再び一緒に暮らし始めた。二人は結婚し、ロシアで二人の息子が生まれた。\n2022年12月、エドはロシアの旅券を手にした。あの夏、空港で足止めされてから九年が過ぎていた。'
AFTER_EN = '\n\nEd’s life after the airport · Historical note\nIn 2014, Ed and Lindsay, whom he had left behind in Hawaii, shared a home again, this time in Moscow. They married and had two sons in Russia.\nIn December 2022, Ed received a Russian passport. Nine years had passed since that summer stranded at the airport.'
WHATIF_JA = '\n\n※この結末は史実ではありません（ゲーム上のIF）。'
WHATIF_EN = '\n\nThis ending did not happen. It is a game "what if".'
endings = {
 'END_TRUE': E('escaped', '消せないもの', 'What Cannot Be Buried',
   '2013年8月1日、彼はシェレメチェボ空港を出た。文書は一枚も持っていなかった。\n記事は世界中で続いた。2015年、米国議会は通話記録の大量収集を終わらせる法律を通した。2020年、米連邦控訴裁判所は、彼が明かした計画の一つを違法と判断した。\n香港で彼を匿った家族は、2019年と2021年に、カナダへ渡った。\n望んだ行き先ではなかった。それでも、あの夏に明るみに出たことは、もう誰にも消せない。' + AFTER_JA,
   'On August 1, 2013, he walked out of Sheremetyevo carrying no documents.\nThe stories kept coming. In 2015 Congress passed a law ending bulk collection of phone records. In 2020 a federal appeals court found one of the programs he exposed unlawful.\nThe families who hid him in Hong Kong reached Canada in 2019 and 2021.\nIt was not where he had meant to end up. But what came to light that summer could never be buried again.' + AFTER_EN),
 'END_PUB': E('escaped', '代償', 'The Price',
   '彼は空港を出た。記事は出た。だが、どこかで残した足跡が、彼の物語を他人の手に渡した。\n「彼はいったい何を持ち出し、誰に渡したのか」。その問いは、何年も消えなかった。' + '\n\n※この結末は史実と異なります。' + AFTER_JA,
   'He walked out of the airport. The stories ran. But somewhere along the way the footprints he left handed his story to others.\n"What did he take, and who got it?" The question never went away.' + '\n\nThis version differs from history.' + AFTER_EN),
 'END_LATAM': E('neutral', 'もしも', 'What If',
   'ある小国の大統領機は、どこの国の上空も通らないよう遠回りを重ね、南米の滑走路に降りた。彼は庇護を得た。\nだがその国の政権は、いつか変わる。迎えに来る者の手は、長い。' + WHATIF_JA,
   "A small nation's presidential jet zigzagged around every hostile sky and landed on a runway in South America. He was granted asylum.\nBut governments change. And the hands that come looking reach far." + WHATIF_EN),
 'LOSS_EXTRADITED_EUROPE': E('captured', '引渡し', 'Extradited', '欧州の空港に降りて四日目、米国からの要請が届いた。政府は「法の手続きに従う」とだけ言った。' + WHATIF_JA, "Four days after landing in Europe, the US request arrived. The government said only that it would 'follow due process'." + WHATIF_EN),
 'LOSS_SEIZED_LATAM': E('captured', '連行', 'Taken', '乗り継ぎの空港で、彼は「別室へ」と案内された。その先の便の乗客名簿に、彼の名前はなかった。' + WHATIF_JA, "At the connecting airport he was shown 'to another room'. His name was not on the next flight's manifest." + WHATIF_EN),
 'LOSS_DISCREDITED': E('failed', '敵国のスパイ', "The Enemy's Spy", '着いた国の名前が、すべてを決めた。明かした計画の話は消え、「どの国に何を売ったか」だけが語られた。' + WHATIF_JA, "The name of the country decided everything. Talk of the programs vanished; the only question left was what he had sold, and to whom." + WHATIF_EN),
 'caught_heat': E('captured', '拘束', 'Detained', '気づいたときには、両側に男が立っていた。足跡は、すべて自分が残したものだった。' + WHATIF_JA, 'By the time it registered, a man stood on either side. Every footprint they followed was one I left.' + WHATIF_EN),
 'LOSS_HAWAII_INTERCEPT': E('captured', '傍受', 'Intercepted', '照合しないまま送った鍵は、彼女のものではなかった。その数日後、ハワイの職場に、聞き慣れない部署の人間が来た。' + WHATIF_JA, "The key he never checked was not hers. A few days later, people from an unfamiliar office turned up at his work in Hawaii." + WHATIF_EN),
 'LOSS_HAWAII_AUDIT': E('captured', '監査', 'Audited', '休職の届けを出したあとも、持ち出しを続けた。停止されたはずのアカウントの記録が見直され、出発の前に呼び出しがかかった。' + WHATIF_JA, 'He kept carrying material out after filing for leave. The suspended account was reviewed, and he was called in before he could fly.' + WHATIF_EN),
 'LOSS_HAWAII_SUSPECT': E('captured', '足止め', 'Held at Home', '彼がまだハワイにいるうちに、最初の記事が出た。閲覧記録は数日で一人に絞られ、空港に向かう前に、ドアがノックされた。' + WHATIF_JA, 'The first story ran while he was still in Hawaii. The access logs narrowed to one man within days, and the knock came before he left for the airport.' + WHATIF_EN),
 'LOSS_TRACED': E('captured', '特定', 'Traced', 'その日の午後、ハワイの職場に、聞き慣れない部署から人が来た。記者は、一行も書けなかった。' + WHATIF_JA, 'That afternoon, people from an unfamiliar office came to the Hawaii site. The reporters never wrote a line.' + WHATIF_EN),
 'LOSS_TRACED_PHONE': E('captured', '特定', 'Traced', 'たった一度の通話だった。翌朝、建物の前にパトカーが二台止まった。匿ってくれた家族も、事情を聴かれた。' + WHATIF_JA, 'It was one call. The next morning two police cars stopped outside the building. The family who hid him were questioned too.' + WHATIF_EN),
 'LOSS_BURIED': E('failed', '黙殺', 'Buried', '内部の窓口に、何度も手紙を書いた。返ってきたのは、規則の番号と、配置換えの通知だけだった。計画は、その後も続いた。' + WHATIF_JA, 'He wrote to the internal channels again and again. What came back was a regulation number and a transfer notice. The programs went on.' + WHATIF_EN),
 'LOSS_ENDANGERED': E('failed', '巻き添え', 'Collateral', '彼女は、すべてを知った。そして、すべてを問われる立場になった。彼は出発をやめた。' + WHATIF_JA, 'She knew everything now. And she would be asked about all of it. He never left.' + WHATIF_EN),
 'LOSS_ENDANGERED_HOSTS': E('failed', '巻き添え', 'Collateral', '近所の誰かが、見慣れない白人の男のことを話した。警察が来たのは、彼ではなく、家族のほうだった。' + WHATIF_JA, 'A neighbour mentioned a strange white man. When the police came, it was for the family, not for him.' + WHATIF_EN),
 'LOSS_ARRESTED_UK': E('captured', '逮捕', 'Arrested', '記事が出た翌朝、ロンドンのホテルのドアが叩かれた。英国は、米国のいちばん近い同盟国だった。' + WHATIF_JA, "The morning after the first story, someone knocked on his London hotel door. Britain was America's closest ally." + WHATIF_EN),
 'LOSS_ARRESTED_US': E('captured', '逮捕', 'Arrested', '記者と会ったその日のうちに、FBIが来た。ドレイクと同じ道だった。' + WHATIF_JA, "The FBI came the same day he met the journalists. It was Drake's road all over again." + WHATIF_EN),
 'LOSS_EXTRADITED_ICELAND': E('captured', '引渡し', 'Extradited', 'レイキャビクの静かな街は、記事が出た瞬間、静かではなくなった。条約は古く、手続きは速かった。' + WHATIF_JA, 'Reykjavik was quiet until the first story ran. The treaty was old, and the process was quick.' + WHATIF_EN),
 'LOSS_ARRESTED_MIRA': E('captured', '逮捕', 'Arrested', '昼前、廊下にカメラと記者が押し寄せた。その後ろに、制服が見えた。' + WHATIF_JA, 'Before noon, cameras and reporters flooded the corridor. Behind them came uniforms.' + WHATIF_EN),
 'LOSS_ARRESTED_ROUTE': E('captured', '逮捕', 'Arrested', '乗り継ぎの空港で、係員が旅券を見て首を振った。そこは、米国の同盟国だった。' + WHATIF_JA, "At the connecting airport, an agent looked at his passport and shook her head. It was a US ally's soil." + WHATIF_EN),
 'LOSS_ARRESTED_GATE': E('captured', '逮捕', 'Arrested', '無効な旅券で搭乗口を突破しようとした男は、その場で取り押さえられた。17A席は、空いたまま飛んだ。' + WHATIF_JA, 'A man with a void passport tried to push through a gate and was stopped on the spot. Seat 17A flew empty.' + WHATIF_EN),
 'LOSS_ARRESTED_HOLDER': E('captured', '逮捕', 'Arrested', '片道の旅券は、約束どおり、まっすぐ米国へ向かった。到着ゲートで、彼を待つ人々がいた。' + WHATIF_JA, 'The one-way passport did what it promised: straight to the United States. People were waiting at the arrival gate.' + WHATIF_EN),
 'LOSS_EXTRADITED': E('captured', '引渡し', 'Extradited', '香港の裁判は、何年も続いた。保釈は認められなかった。その間、彼は一言も話せなかった。' + WHATIF_JA, 'The Hong Kong case dragged on for years. Bail was denied. He could not say a word the whole time.' + WHATIF_EN),
 'LOSS_EXTRADITED_LATE': E('captured', '引渡し', 'Extradited', '一日待った。その一日で、書類は直された。出国審査の画面に、彼の名前が赤く光った。' + WHATIF_JA, 'He waited one more day. In that day the papers were fixed. His name lit up red on the immigration screen.' + WHATIF_EN),
 'LOSS_COMPROMISED': E('failed', '取引材料', 'Bargaining Chip', '保護と引き換えに機密を取引しようとした。そんな話が外に漏れた。その日から、彼の告発は「スパイの物語」として語られるようになった。' + WHATIF_JA, 'Word got out that he had tried to trade secrets for protection. From that day on, his disclosure was told as a spy story.' + WHATIF_EN),
 'LOSS_COMPROMISED_CHINA': E('failed', '取引材料', 'Bargaining Chip', '北京の保護を求めた瞬間、評論家たちの言葉は「証拠」になった。' + WHATIF_JA, "The moment he asked Beijing for protection, the pundits' claims became 'proof'." + WHATIF_EN),
 'LOSS_INTERCEPTED': E('captured', '強制着陸', 'Forced Down', '大統領機は、ヨーロッパの上空で行き場を失い、着陸を命じられた。機内の捜索は、すぐに終わった。' + WHATIF_JA, 'The presidential jet ran out of sky over Europe and was ordered down. The search of the cabin did not take long.' + WHATIF_EN),
 'BAD_DUMP': E('failed', '告発の失敗', 'Failed Disclosure', '彼はすべてをネットに置いた。名前も、作戦も、関係のない誰かの写真も。人々が議論したのは計画ではなく、彼の無責任さだった。' + WHATIF_JA, 'He put everything online. Names, operations, strangers\' photos. People argued not about the programs but about his recklessness.' + WHATIF_EN),
}

out = {
 'destinationCards': DEST_CARDS,
 'meta': {'id': 'snow-escape', 'version': '0.1.0', 'title': T('VERAX', 'VERAX'),
   'kicker': T('実話に基づくアドベンチャー', 'An adventure based on a true story'),
   'subtitle': T('真実を語る者', '“Truth-teller”'),
   'start': 'pr_01_tunnel', 'startTime': CLOCK['pr_01_tunnel'].strftime('%Y-%m-%dT%H:%M:%SZ'), 'startItems': [],
   'heat': {'initial': 30, 'max': 100, 'captureEnding': 'caught_heat'},
   'defaultResponse': T('今それをしても、心拍数が上がるだけだ。', 'Doing that now would only raise the heart rate.'),
   'titleMusic': 'title', 'missionBoard': MISSION_BOARD},
 'verbs': {'wait': T('待つ', 'Wait'), 'decide': T('決める', 'Decide')},
 'flags': {},
 'counters': {'trace': {'initial': 0, 'min': 0, 'max': 100, 'track': True}, 'disclosure': {'initial': 0, 'min': -100, 'max': 100}},
 'characters': {k: {'name': v} for k, v in CHARS.items()},
 'items': {},
 'scenes': scenes,
 'triggers': [],
 'endings': endings,
}
def strip_time_before_goto(x):
    """Each scene sets its own clock (clockMode set), so a time jump right before a goto only distorts the HUD."""
    if isinstance(x, list):
        out_ = [strip_time_before_goto(v) for v in x]
        return [v for i, v in enumerate(out_) if not (isinstance(v, dict) and set(v) == {'time'} and i + 1 < len(out_) and isinstance(out_[i + 1], dict) and 'goto' in out_[i + 1])]
    if isinstance(x, dict):
        return {k: strip_time_before_goto(v) for k, v in x.items()}
    return x
out['scenes'] = strip_time_before_goto(out['scenes'])
def strip_think_time(x):
    """D-017/R-THINKDATE (Director 2026-12-18): thinking never moves the clock, so 考える targets carry no `time`."""
    if isinstance(x, list):
        return [strip_think_time(v) for v in x if not (isinstance(v, dict) and set(v) == {'time'} and isinstance(v['time'], (int, float)))]
    if isinstance(x, dict):
        return {k: strip_think_time(v) for k, v in x.items()}
    return x
for _s in out['scenes'].values():
    for _c in _s['commands']:
        if _c['verb'] == 'think':
            _c['targets'] = strip_think_time(_c['targets'])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
blob = json.dumps(out, ensure_ascii=False, indent=1)
for path in (OUT, os.path.join(os.path.dirname(OUT), '../../src/data/scenario.json')):
    with open(path, 'w', encoding='utf-8') as output:
        output.write(blob)
print('wrote', OUT, len(scenes), 'scenes', len(endings), 'endings')

# ---------- per-chapter files for the validator (full-game BFS explodes) ----------
import copy
CH = {'P': ('pr_',), 'C1': ('h_', 'p0'), 'C2': ('c2_',), 'C3': ('c3_',), 'C4': ('c4_',)}
START = {'P': 'pr_01_tunnel', 'C1': 'h_home', 'C2': 'c2_01_room', 'C3': 'c3_01_lawyer', 'C4': 'c4_01_transfer'}
GOOD = {  # canonical flags a careful player has on entering each chapter
 'C2': {'leave_ok': True, 'plan_when': 'after_meet', 'plan_identity': 'later', 'disclosure': 40, 'ev_five_eyes_doc': True, 'ev_xks_training': True, 'ev_poitras_binney_article': True, 'ev_hk_extradition_law': True},
 'C3': {'revealed': True, 'disclosure': 60, 'ev_five_eyes_doc': True, 'ev_poitras_binney_article': True, 'ev_hk_extradition_law': True, 'ev_xks_training': True},
 'C4': {'revealed': True, 'handover_all': True, 'carry_nothing': True, 'disclosure': 60, 'ev_five_eyes_doc': True, 'ev_harrison_route': True, 'inf_i_no_leverage': True, 'inf_i_airspace': True},
}
def rewrite(node, prefix):
    if isinstance(node, list): return [rewrite(n, prefix) for n in node]
    if isinstance(node, dict):
        if 'goto' in node and not node['goto'].startswith(prefix):
            return {'ending': 'CHAPTER_CLEAR'}
        return {k: rewrite(v, prefix) for k, v in node.items()}
    return node
for ch, prefix in CH.items():
    c = copy.deepcopy(out)
    c['scenes'] = {k: rewrite(v, prefix) for k, v in out['scenes'].items() if k.startswith(prefix)}
    c['meta']['start'] = START[ch]
    c['meta']['startTime'] = CLOCK[START[ch]].strftime('%Y-%m-%dT%H:%M:%SZ')
    c['flags'] = GOOD.get(ch, {})
    blob = json.dumps(c['scenes'])
    c['endings'] = {k: v for k, v in c['endings'].items() if f'"{k}"' in blob}
    c['meta']['heat']['captureEnding'] = 'CHAPTER_CLEAR' if 'caught_heat' not in blob else 'caught_heat'
    c['endings']['CHAPTER_CLEAR'] = E('neutral', '章クリア', 'Chapter clear', '（検証用）', '(validation only)')
    json.dump(c, open(OUT.replace('scenario.json', f'chapter_{ch}.json'), 'w'), ensure_ascii=False, indent=1)
print('wrote chapter files')
