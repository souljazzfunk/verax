"""Hawaii mission board (R2_mechanics_spec §1, §10). Data only: the engine draws it.

Shape (schemas/data_format.md "missionBoard"):
  {if: cond,                      board is shown while this holds
   tasks: [{id, label{ja,en}, done: cond, available: cond,
            note: {flag, text{ja,en}, after: [task ids], before: [task ids]}}]}
The order is never shown until the player has solved the deduction behind note.flag.
"""

def T(ja, en): return {'ja': ja, 'en': en}

AFTER_C = 'clapper_done'   # after the March 12 hearing the board tasks open

BOARD = {
  'if': {'all': ['h_intro', {'not': {'visited': 'h_depart'}}]},
  'tasks': [
    {'id': 'MB1', 'label': T('記者を選ぶ', 'Choose the journalist'), 'done': {'all': ['chose_journalist', {'any': ['!x2_got', 'x3_sent']}]}, 'available': None},  # R4: decided at home; reopens while Greenwald is silent, until Poitras
    {'id': 'MB2', 'label': T('安全な連絡手段を作る', 'Set up a safe channel'), 'done': {'all': ['x4_got', 'x5_checked']}, 'available': 'chose_journalist'},  # 05: the channel is safe only once the key is verified
    {'id': 'MB3', 'label': T('安全な回線で見本を送り、返事を確かめる', 'Send a sample securely and check for a reply'), 'done': 'x6_got', 'available': 'x5_checked',
     'note': {'flag': 'inf_i_verify_then_send', 'after': ['MB2'],
              'text': T('文書は、相手の鍵を別の経路で照合してから送る', "Send documents only after checking their key another way")}},
    {'id': 'MB4', 'label': T('渡すものを絞る', 'Decide what to hand over'), 'done': 'mb4', 'available': AFTER_C},
    {'id': 'MB5', 'label': T('職場の外へ持ち出す', 'Get it out of the building'), 'done': 'mb5', 'available': AFTER_C},
    {'id': 'MB6', 'label': T('公開の段取りを決める', 'Agree the publication plan'), 'done': {'all': ['mb6', 'gellman_contact']}, 'available': 'x6_got',
     'note': {'flag': 'inf_i_publish_after_exit',
              'text': T('最初の記事は、国を出てから', 'The first story runs after you have left the country')}},
    {'id': 'MB7', 'label': T('休職を申請する', 'Request leave'), 'done': 'mb7', 'available': AFTER_C,
     'note': {'flag': 'inf_i_carry_before_leave', 'after': ['MB5'],
              'text': T('休職中は閲覧が止まり、記録が見直される', 'On leave, access stops and the logs get reviewed')}},
    {'id': 'MB8', 'label': T('行き先を決める', 'Choose where to go'), 'done': 'mb8', 'available': AFTER_C,
     'note': {'flag': 'inf_i_where_first', 'before': ['MB6'],
              'text': T('航空券の手配がある。行き先を決めてから合流の日程を詰める', 'Choose where to meet before fixing dates so they can book flights')}},
    {'id': 'MB9', 'label': T('リンゼイに残す言葉', 'What to leave Lindsay'), 'done': 'mb9', 'available': AFTER_C},
  ],
}
