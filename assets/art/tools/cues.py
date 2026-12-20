import json
from pathlib import Path
SC={
 'pr_01_tunnel':('hi_tunnel_ops',[]),
 'pr_02_break':('hi_tunnel_breakroom',[]),
 'h_home':('hi_home_night',[]),
 'h_spot_mall':('hi_spot_mall',['usb']),
 'h_spot_res':('hi_spot_res',['usb']),
 'h_spot_beach':('hi_spot_beach',['usb']),
 'h_spot_lib':('hi_spot_lib',['usb']),
 'h_spot_univ':('hi_spot_univ',['usb']),
 'h_spot_hotel':('hi_spot_hotel',['usb']),
 'h_spot_harbor':('hi_spot_harbor',['usb']),
 'h_spot_airport':('hi_spot_airport',['usb']),
 'h_spot_roof':('hi_spot_roof',['usb']),
 'h_spot_other':('hi_car_night',['usb']),
 'h_spot_town':('hi_spot_town',['usb']),
 'p03_car':('hi_kunia_car',[]),
 'p01_breakroom':('hi_tunnel_breakroom',['tv_hearing','badge']),
 'p02_desk':('hi_tunnel_ops',['cube']),
 'h_depart':('hi_home_night',['suitcase']),
 'h_airport':('hi_hnl_airport',[]),
 'c2_01_room':('hk_mira_1014',[]),
 'c2_02_alligator':('hk_mira_alligator',['cube']),
 'c2_03_rules':('hk_mira_1014',['journalists','pillows']),
 'c2_04_interview':('hk_mira_1014',['journalists','pillows']),
 'c2_05_story':('hk_mira_1014',['journalists','pillows','tv_on']),
 'c2_05b_prism':('hk_mira_1014',['journalists','pillows','tv_on']),
 'c2_06_alarm':('hk_mira_1014',['journalists','pillows','alarm']),
 'c2_07_reveal':('hk_mira_1014',['journalists','pillows','camera']),
 'c2_08_escape':('hk_mira_1014',['day','pillows']),
 'c3_01_lawyer':('hk_nathan_rain',[]),
 'c3_02_laichikok':('hk_flat_lck',['rain','family']),
 'c3_03_fight':('hk_flat_lck',['rain','family','tv_on','papers']),
 'c3_04_shamshuipo':('hk_flat_ssp',['rain','family','child']),
 'c3_05_paperwork':('hk_flat_ssp',['papers','tv_on']),
 'c3_06_thirty':('hk_flat_ken',['papers','laptop']),
 'c3_07_airport':('hk_airport_counter',['lawyer_far']),
 'c4_01_transfer':('ru_svo_passport',['official']),
 'c4_02_suits':('ru_svo_lounge',['offer']),
 'c4_03_seat':('ru_svo_terminal_f',['press','tv_on']),
 'c4_04_nowhere':('ru_svo_room',[]),
 'c4_05_morales':('ru_svo_room',[]),
 'c4_06_meeting':('ru_svo_backroom',[]),
 'c4_06b_holder':('ru_svo_room',[]),
 'c4_07_outside':('ru_svo_exit',[]),
}
FA={'villain':'fa_offer','buried':'fa_screens','traced':'fa_screens','arrested':'fa_lights','extradited':'fa_lights','endangered':'fa_door'}
_SCN=json.load(open(Path(__file__).resolve().parents[3]/'narrative/build/scenario.json'))['scenes']
for t,a in FA.items():
    for r in ('hi','hk','ru'):
        if f'fa_{t}_{r}' in _SCN: SC[f'fa_{t}_{r}']=(a,[])
WHEN={'c2_01_room':[{'if':'door_pillows','states':['pillows']}],
      'c2_08_escape':[{'if':'packed','states':['packed']}]}
for room in ('c4_04_nowhere', 'c4_05_morales', 'c4_06b_holder'):
    WHEN[room]=[{'if':flag, 'states':[state]} for flag,state in (
        ('shirt_hung','laundry'), ('receipts','supper'), ('books_here','books'))]
CMD={}
def c(keys,**v):
    for k in keys.split(): CMD[k]=v
# prologue
c('pr_01_tunnel/look:logs',cutin='ci_dashboard')
c('pr_01_tunnel/look:calls',cutin='ci_pillar_calls'); c('pr_01_tunnel/look:prism',cutin='ci_pillar_prism'); c('pr_01_tunnel/look:xks',cutin='ci_pillar_xks')
c('pr_02_break/look:clipping',cutin='ci_newspaper')
c('p01_breakroom/look:tv',cutin='ci_tv_hearing')
c('p02_desk/look:monitor',cutin='ci_dashboard'); c('p02_desk/look:heatmap',cutin='ci_heatmap'); c('p02_desk/look:partners',cutin='ci_partners')
# Hawaii home hub + comms spots
c('h_home/look:article',cutin='ci_paper_poitras'); c('h_home/look:briefing',cutin='ci_slides'); c('h_home/look:news',cutin='ci_tv_news_us')
c('h_home/look:check_keys',cutin='ci_key_compare'); c('h_home/use:mb4',cutin='ci_cards',add=['cards']); c('h_home/use:mb8',cutin='ci_flight_search')
c('h_home/use:mb9',cutin='ci_note',add=['note']); c('h_home/use:home_line',cutin='ci_mail_plaintext')
for s in ('mall','res','beach','lib','univ','hotel','harbor','airport','roof','town','other'):
    c(f'h_spot_{s}/use:inbox',cutin='ci_mail_encrypted'); c(f'h_spot_{s}/use:send',add=['sending']); c(f'h_spot_{s}/use:research',cutin='ci_flight_search')
    c(f'h_spot_{s}/move:leave',remove=['sending','usb'])
c('h_depart/think:lindsay',add=['lindsay'])
c('h_airport/move:board',cutin='ci_departures')
# Mira
c('c2_01_room/look:door',cutin='ci_door_gap'); c('c2_01_room/use:phone',cutin='ci_phone_unplug',cutinStates=['unplugged'])
c('c2_01_room/look:window',cutin='ci_window_slit'); c('c2_01_room/look:ethics',cutin='ci_paper_ethics'); c('c2_01_room/use:laptop c2_05_story/use:laptop',cutin='ci_mail_encrypted')
c('c2_02_alligator/look:pocket c3_04_shamshuipo/talk:child',cutin='ci_cube')
c('c2_03_rules/look:ceiling',cutin='ci_smoke_detector'); c('c2_03_rules/talk:phones',cutin='ci_phones_away')
c('c2_04_interview/show:ids',cutin='ci_ids')
c('c2_05_story/look:tv c2_05b_prism/look:tv c2_07_reveal/look:tv c3_01_lawyer/look:news c3_03_fight/look:news c3_05_paperwork/look:news c3_05_paperwork/look:iceland c4_04_nowhere/look:tv c4_06b_holder/look:tv c4_03_seat/look:james',cutin='ci_tv_news')
c('c2_06_alarm/call:front',cutin='ci_phone_unplug'); c('c2_06_alarm/wait:wait',remove=['alarm'])
c('c2_07_reveal/look:preview',cutin='ci_camera_preview')
# Mira escape
c('c2_08_escape/look:lobby',cutin='ci_lobby_press'); c('c2_08_escape/look:door',cutin='ci_door_gap')
c('c2_08_escape/use:disguise',cutin='ci_mirror',cutinStates=['cap']); c('c2_08_escape/use:pack',add=['packed'])
c('c2_08_escape/call:lawyer',cutin='ci_waiting_car')
c('c2_08_escape/move:out',art='hk_mira_service',add=['door_open','car'])
# Hong Kong hiding
c('c3_01_lawyer/move:night',cutin='ci_hk_night_car'); c('c3_01_lawyer/move:day',cutin='ci_hk_street')
c('c3_02_laichikok/look:window',cutin='ci_hk_window'); c('c3_02_laichikok/look:paper',cutin='ci_paper_frontpage')
c('c3_02_laichikok/move:outside',cutin='ci_newsstand'); c('c3_02_laichikok/call:ownphone',cutin='ci_own_phone')
c('c3_03_fight/look:paper',cutin='ci_paper_interview'); c('c3_03_fight/look:pundit c3_06_thirty/look:news',cutin='ci_tv_news_us')
c('c3_04_shamshuipo/look:street',cutin='ci_hk_street'); c('c3_04_shamshuipo/move:outside',cutin='ci_hk_food')
c('c3_06_thirty/talk:harrison',cutin='ci_safe_conduct',add=['harrison']); c('c3_06_thirty/use:map',cutin='ci_route_map',add=['map'])
c('c3_06_thirty/use:laptop',remove=['laptop']); c('c3_06_thirty/move:airport',cutin='ci_cash_pillow',add=['packed'])
# the two counters (same composition; HK clears, Moscow denies)
c('c3_07_airport/show:passport',add=['passport','checking'])
c('c3_07_airport/move:board',add=['cleared'],remove=['checking'])
c('c4_01_transfer/show:passport',cutin='ci_passport_screen',add=['passport','denied'])
# Moscow
c('c4_03_seat/look:tv',cutin='ci_empty_seat'); c('c4_05_morales/look:map',cutin='ci_airspace')
c('c4_06b_holder/ask:papers',add=['books'])
c('c4_04_nowhere/talk:trade',art='ru_svo_lounge',add=['refused'])
CHOICE={'c2_03_rules/use:laptop#1':{'cutin':'ci_red_hood'},'c4_02_suits/talk:answer#2':{'add':['refused'],'remove':['offer']}}
out={'version':'0.6.0','owner':'07 Art Director',
 'doc':'scenes: art + base states per scenario scene (overrides scenario art). when: extra states if a scenario condition holds. commands: "scene/verb:target" -> cutin (close-up shown while that command plays, closed when control returns), cutinStates (states applied inside the cut-in), add/remove (scene states that stay for the rest of the visit), art (full scene change until the next scene). choices: "scene/verb:target#index" -> same keys, for a pick inside a choice.',
 'scenes':{k:{'art':a,'states':s,**({'when':WHEN[k]} if k in WHEN else {})} for k,(a,s) in SC.items()},
 'commands':CMD,'choices':CHOICE}
out['portraits']={k:k for k in ['greenwald','poitras','macaskill','gellman','harrison','kucherena','tibbo','ho','lindsay','kay','supervisor','neighbor','front_desk','suits','wong','maricel','ravin','dilini','saman']}
json.dump(out,open(Path(__file__).resolve().parents[1]/'cues.json','w'),indent=1,ensure_ascii=False)
print(len(SC),len(CMD))
