# 04 追跡者・人物・監視プログラム・前歴・法的配慮（リサーチノート）

- 作成日: 2026-12-15（調査担当: リサーチ・サブエージェント）
- 対象: スノーデン事件を題材にしたナラティブ・アドベンチャー（日英バイリンガル予定）
- 記法:
  - **【確定】** 複数の一次・主要報道/公文書で裏づけあり
  - **【主張】** 当事者（本人・政府・弁護士・回想録）の主張。反証や異論あり得る
  - **【噂・未確認】** 匿名情報源のみ、または否定・反論が強いもの
  - **【要確認】** 本調査で一次確認しきれなかったもの（記憶・二次情報ベース）。実装前に再確認
- 時刻: 現地時刻 →（JST）。2013年夏の時差: ハワイHST=JST−19h / 米東部EDT=JST−13h / 香港HKT=JST−1h / モスクワMSK(2013年はUTC+4)=JST−5h / ロンドンBST=JST−8h / ウィーンCEST=JST−7h / リオBRT=JST−12h
- 注意: 調査の途中でWebFetchの上限（1時間100件）に達した。後半の一部項目は検索結果の見出しと既知の公知情報で補っており、そうした項目には【要確認】を付けた。

---

## 0. 要約（ゲーム設計者向け）

1. NSAが「誰が漏らしたか」をはっきり知ったのは、本人が名乗り出た **2013-06-09（米東部）** の動画だった（Reuters/Free Beacon、匿名情報源）。ただし、5月下旬の無断不在の時点で、Booz AllenとNSA保安部門（通称 **Q Group**）は所在を探し始めていた【主張/匿名】。
2. 起訴状（刑事告訴状）は **6/14** にバージニア州東部地区で秘密裏に提出された。報道で表に出たのは **6/21**（本人の30歳の誕生日）で、正式な開示は数日後（§1.3参照）。香港への仮逮捕請求は **6/15**。香港は **6/23**、「書類が法的要件を満たさない」として出国を止めなかった。
3. 6/23以降、追跡の主役は「記者の群れ」になる。シェレメチェヴォの乗継エリア、ハバナ行きSU150の空席（6/24）、そしてモラレス大統領機のウィーン足止め（7/2–3）。
4. 英国の圧力はガーディアン本社地下でのハードディスク破壊（**7/20**）と、デビッド・ミランダのヒースロー9時間拘束（**8/18**）。
5. 脅しの言葉としては、BuzzFeed（2014-01-16）が報じた匿名の国防総省関係者の “I would love to put a bullet in his head” が象徴的。ただし発言者は全員匿名。

---

## 1. 追跡者と圧力のタイムライン

### 1.1 漏洩前〜発覚（2013年5月〜6月9日）

| 日付（現地 → JST） | 出来事 | 区分 | 出典 |
|---|---|---|---|
| 2013-05頃（ハワイ） | スノーデンが上司に「てんかんの治療」を理由に休暇を申請 | 【確定】(NBC timeline) | S2 |
| 2013-05-20（HST）→ 5/21 JST | ハワイを出国し、香港に到着（到着日は香港時間で5/20とされる）。リンジーには「出張」と伝えていた | 【確定/回想録】 | S2, S3, S12 |
| 05-20〜21 | 初日はIcon Hotelに泊まり、5/21から**The Mira Hong Kong（Room 1014）**に本名で滞在し続けた | 【主張】(Greenwald/Intercept 2017。ホテル記録はTibbo弁護士が入手し、NYTのCharlie Savageが真正性を確認したという) | S13 |
| 異説 | 「6/1までMiraにいなかった（空白の11日間）」という説。WSJ 2013-06-10が出所で、Edward Jay Epsteinらがロシア・中国との接触を示唆するのに使った | 【噂・反証あり】 | S13 |
| 05月下旬 | 休暇から戻らないため、まず**Booz Allen**が所在確認を始め、見つからないことを政府に報告した。政府要員が「数日間現地で捜索」したが発見できなかった | 【主張/匿名】(Reuters/Mark Hosenball経由、2013-06-12) | S4 |
| 05月下旬〜 | NSAの内部警察「Associate Directorate for Security and Counterintelligence」（通称**Q Group**）が不在に気づき、追跡を始めた。局内は “complete freakout mode” だったという | 【主張/匿名】(Daily Beast, Eli Lake, 2013-06-10) | S5, S6 |
| 06-05（EDT）→ 06-06 JST | ガーディアンがVerizon通話記録命令を報道。Q Groupはこの時点でスノーデンを「最有力容疑者」としたという | 【確定】(報道)/【主張】(容疑者特定) | S6, S7 |
| 06-06 頃 | **NSAの捜査員がワイパフ（Waipahu）の自宅を訪れ、捜索した**とされる（Wikipedia「Lindsay Mills」。Permanent Record所収のリンジーの日記が出典）。日記にはその後、FBIの事情聴取や尾行への不安も書かれている | 【主張/回想録】。日付と主体（NSAかFBIか）の細部は【要確認】 | S3, S12 |
| 06-09（EDT 午後）→ 06-10 早朝 JST | ガーディアンが本人の実名・動画インタビューを公開（撮影はPoitras、聞き手はGreenwald。撮影地はMira） | 【確定】 | S2 |

> **ゲーム用メモ:** 「NSAはいつ気づいたか」には3つの層がある。(a) 無断不在の把握（5月下旬、Booz/Q Group）、(b) 漏洩元としての疑い（6/5の初報直後）、(c) 確定（6/9に本人が名乗り出た時点）。追跡側の視点パートを作るなら、この3段階が自然な緊張の流れになる。

### 1.2 家族・恋人への捜査

- **リンジー・ミルズ**: 5/20にスノーデンが出国したあと、自宅にNSAの訪問と捜索があった（6/6頃、上記）。続いてFBIの聴取を受けたと日記に書かれている【主張/回想録】。6/10に自分のブログへ「しばらく書かない」と投稿し、まもなく記事を削除した【確定】。その後約7か月、メディアへの発言はなかった【確定】。S3
- **ロニー・スノーデン（父）**: **2013-06-10（月, EDT）**、ペンシルベニア州アッパー・マカンジー郡区の自宅にFBI捜査官2名が来訪した【確定】(CBS Philadelphia)。S8。7月下旬には、FBIから「モスクワへ行って息子を説得してほしい」と打診されたが断った、と本人が話している【確定（本人の発言として報道）】(Moscow Times 2013-07-31)。S9。2013年10月にモスクワを訪れ、息子と再会した【要確認：10/10頃】。

### 1.3 法的追及

| 日付 | 出来事 | 区分 | 出典 |
|---|---|---|---|
| 06-10 | 米当局が「スノーデンは香港にいる」と把握（DOJ声明） | 【確定】 | S10 |
| 06-11 | Booz Allen Hamiltonが解雇 | 【確定】 | S2 |
| **06-14（EDT）** | 東部バージニア地区連邦地裁に刑事告訴状が提出され、逮捕令状が出た。罪状は18 U.S.C. §793(d)（国防情報の無許可伝達）、§798(a)(3)（通信情報の故意伝達）、§641（政府財産の窃盗）。最初の2つはスパイ活動法（Espionage Act）の条項 | 【確定】 | S10, S11 |
| 06-15 | 米国が米・香港間の引渡協定にもとづき、仮逮捕を請求 | 【確定】 | S10 |
| 06-17 | 香港が受領を確認し、「検討中」と回答 | 【確定】 | S10 |
| **06-21（EDT）** → 06-22 JST | 告訴状の存在が報道で明らかになる。この日は本人の30歳の誕生日。告訴状自体の正式な開示は翌週とする資料もある | 【確定】(報道日)／正式な開示日は【要確認】 | S11 |
| 06-21 | 香港が追加情報を要求 | 【確定】 | S10 |
| 06-22〜23 | 米国務省が旅券を失効させる（報道では6/22付、公表は6/23） | 【確定】(失効)／日付は【要確認】 | S2 |
| **06-23 16:05 HKT（17:05 JST）**（出国は同日午前、SU213定刻10:55 HKT） | 香港政府が声明を出す。「合法的かつ通常の経路で第三国へ自らの意思で出国」「米側の書類は香港法の要件を完全には満たさず、出国を制限する法的根拠がない」。米国による香港へのハッキング報道について説明も求めた。後日、米側の書類にミドルネームの誤記（Joseph/James）や旅券番号の欠落があったとも主張した | 【確定】 | S14, S15 |
| 06-26 | DOJが声明で「香港の判断に同意しない」と表明 | 【確定】 | S10 |

### 1.4 香港脱出〜モスクワ（メディアの追跡）

- **06-10（HKT）正午頃** Miraをチェックアウトし、行方不明になる。世界中の記者が香港中のホテルを探し回った【確定】。S16
- **06-10 早朝** 弁護士ロバート・ティボに電話が入る（「ベッドから飛び起きた」）。事務弁護士ジョナサン・マンがスノーデンをホテルから連れ出し、ティボが**難民家族の家に匿う**手はずを整えた。理由は「誰もあのコミュニティに隠れているとは思わない」から【主張】(Tibbo, t-online)。S17
- **火曜の夜（6/18と推定）** 香港の民主派議員で弁護士の**何俊仁（Albert Ho）**、ティボ、マンが民家で夕食をとりながら約2時間の法律相談をした（ピザ、フライドチキン、ソーセージ、ペプシ）【確定（SCMP報道）】。S18
- 何俊仁は後に、香港政府の意向を代弁するという「仲介者（middleman）」が出国を促したと語っている【主張】。S18
- **06-23（日）朝（HKT）** ジョナサン・マンが赤鱲角空港まで付き添い、アエロフロート**SU213**でモスクワへ向かう。WikiLeaksの**サラ・ハリソン**が同行した【確定】。S19。到着はモスクワ夕方（JST深夜）【要確認：便時刻】
- **06-24（MSK）** ハバナ行き（SU150）に搭乗予定で、記者数十人が同じ便に乗り込んだが本人は現れなかった。記者が空席の写真に “He ain't here” と添えて投稿した【確定】。S20
- 6/23〜8/1 シェレメチェヴォ空港の乗継エリアに滞在。記者が張り込んだが、姿はほとんど見られなかった【確定】。S20
- **07-12（MSK）** 乗継エリアで人権団体などと面会し、声明を出した【要確認】
- **08-01（MSK）** 1年間の一時亡命が認められ、ハリソンと空港を出た【確定】。S19, S2

### 1.5 外交圧力

- **2013-06-27 ダカール（セネガル）** オバマ大統領 “I'm not going to be scrambling jets to get a 29-year-old hacker.”【確定】S21
- **2013-07-02夜〜07-03（CEST）** ボリビアのモラレス大統領機（モスクワのエネルギー会議から帰国途中）がウィーンに着陸を余儀なくされた。ボリビア側によれば、ポルトガル・フランス・スペイン・イタリアが領空通過を拒否した。オーストリア当局が「数時間」機内を調べてスノーデン不在を確認し、機体は7/3正午頃に離陸した。ボリビアは「大統領の誘拐」と抗議し、ラパスではフランス大使館前で国旗が燃やされた【確定】。S22
- 7月上旬、WikiLeaks経由で多数の国（20か国超）に亡命申請が出された【確定/要確認：国数】
- エクアドルの「通行証（salvoconducto）」問題: 在ロンドン領事が発行し、コレア大統領が後に「誤り」と述べた【要確認】

### 1.6 英国での圧力

- **2013-07-20（BST）→ 同日 JST夕方** ガーディアン本社（ロンドン、キングス・プレイス）の地下で、GCHQの技術者2名が見守るなか、スノーデン文書の入ったMacBook Proなどを編集幹部が破壊した。技術者の一人は “We can call off the black helicopters” と冗談を言ったという【確定（ガーディアン報道・NPR）】。S23
  - 経緯: その約2か月前、英政府高官がラスブリッジャー編集長に資料の返却か破壊を求めた。ラスブリッジャーの記事（2013-08-19）には “You've had your fun. Now we want the stuff back.” という官僚の言葉が引かれている【確定（記事中の引用として）】。S24
  - 象徴的な行為だったと位置づけられている。写しは米国（NYT・ProPublicaとの共有分）に残っていた【確定】
  - ガーディアンは2014年に破壊の様子を撮った映像を公開した【確定】（Press Gazette）。S25
- **2013-08-18（BST）→ 同日 JST夕方** グリーンウォルドのパートナー、**デビッド・ミランダ**がヒースロー空港で約9時間拘束された（2000年テロリズム法 Schedule 7による上限の時間）。ベルリンからリオへの乗継中で、ポイトラスから預かった資料（暗号化されたドライブなど）を没収された【確定】。S26, S27
  - 2014年に高等法院は拘束を「適法」と判断した。2016年に控訴院は、拘束自体は適法としたが、Schedule 7のジャーナリストへの適用は欧州人権条約と「両立しない」と判断した【確定】。S27
  - ミランダはのちにブラジルの連邦下院議員になり、**2023-05-09に37歳で死去**した【確定】。S27

### 1.7 「殺せ」発言・敵意

- **BuzzFeed（Benny Johnson, 2014-01-16）"America's Spies Want Edward Snowden Dead"** 【確定（報道）/発言者は匿名】S28
  - 匿名の国防総省関係者: “I would love to put a bullet in his head.”
  - 匿名のNSA分析官: “I would personally kill him myself.”
  - 匿名の陸軍情報将校: “In a world where I would not be restricted from killing an American, I personally would go and kill him myself.”
  - 記事には、モスクワで買い物帰りに毒殺される、という想像の場面も出てくる【要確認：細部】
  - ロシア人弁護士クチェレナは、これらの発言を受けて「スノーデンは身の危険を感じている」と述べた【確定】。S28b
- **2013-10-03 ワシントン・ポスト主催イベント** マイケル・ヘイデン元NSA/CIA長官が、スノーデンを「キル・リストに載せる」と冗談を言い、マイク・ロジャーズ下院情報委員長が “I can help you with that” と応じた【確定（複数報道）】。S29
- **ケリー国務長官（2014-05）** スノーデンを “coward” “traitor” と呼んだ【要確認：日付と文言】

### 1.8 中国・ロシア情報機関の関与説

| 内容 | 区分 |
|---|---|
| 香港滞在中の2013-06-12、SCMP（Lana Lam記者）の取材で、NSAが香港・中国本土をハッキングしていると暴露した | 【確定】 |
| 「中国が香港でスノーデンのPCの中身を吸い出した」 | 【噂・未確認】（匿名の西側専門家の推測） |
| 英Sunday Times（2015-06）「ロシアと中国が文書を解読し、英国の工作員が退避を強いられた」 | 【噂・未確認】（匿名の政府情報源のみ。のちに批判を受け、記事の一部が削除されたと報じられた）【要確認】 |
| 米下院情報委員会（HPSCI）報告（2016-09作成、2016-12-22に機密解除版公表）「1.5 million documentsを持ち出した」「ロシアの情報機関と接触し続けている」 | 【主張（議会）】。スノーデンとグリーンウォルドは強く否定し、文書数の根拠も示されていない。キース・アレクサンダーの推定は5万〜20万件 | 
| マイケル・モレル元CIA副長官（代行長官）「中露は勧誘を試みたはずだが、本人は拒否しただろう」 | 【主張（推測）】S13 |
| 「空白の11日間」（5/20〜6/1）に外国機関と接触したという説 | 【噂・反証あり】（Mira記録で否定されたとGreenwaldは主張）S13 |
| 2022-09-26 プーチン大統領の令でロシア国籍を取得 | 【確定】【日付は要確認】S3 |

出典: S30, S31, S13

---

## 2. 主要人物（キャラクター資料）

> 原則: **存命の一般人（難民家族、リンジー、ロニー、ジョナサン・マン）は公表済みの情報だけを使う。** 内面描写は「本人の公的発言・回想録の記述」にもとづくものと「創作」を区別して表示する（クレジット/設定資料に明記）。

### スノーデン陣営・家族

| 人物 | 役割 | 性格・話し方の手がかり | 何をいつ知ったか | センシティビティ |
|---|---|---|---|---|
| **Edward Snowden**（1983-06-21生） | 元CIA職員、NSA契約者（Dell→Booz Allen）、情報源 | 落ち着いた低い声で、技術用語を正確に使う。慎重でユーモアは控えめ。「自分は物語の主役ではない（I'm not the story）」と強調する（Citizenfour）。偽名はGreenwald宛てが “Cincinnatus”、Poitras宛てが “Citizenfour”、Gellman宛てが “Verax” | 2009年（日本勤務時）にSTELLARWINDの機密IG報告を読み、疑問を深めたと回想録で語る【主張】 | 存命・ロシア在住・米国で訴追中。回想録 *Permanent Record*（2019）は米政府の民事訴訟で収益没収の判決が出ている【要確認：金額】。回想録の文章をそのまま大量に使うのは避ける |
| **Lindsay Mills**（1985生） | 恋人→妻（2017年結婚）。アクロバット、ポールダンサー、写真家 | 自分を撮るブログ。明るく芸術家肌（公開情報）。回想録に日記の抜粋がある | 出国の理由は知らされていなかった（「出張」）【主張/回想録】。6/9の報道で知った | **最もセンシティブ。** 存命の私人に近い人物。2014年頃モスクワへ移住し、2020年12月に長男が生まれた（子は2人とされる）。子どもには触れない。ダンス写真など私的な画像は使わない |
| **Lonnie Snowden** | 父。元沿岸警備隊士官 | 保守的な愛国者で、息子を擁護（公の発言多数）。弁護士はBruce Fein | 6/9の報道で知り「衝撃を受けた」【確定】。6/10にFBIが訪問 | 存命の可能性。発言は報道済みのものに限る |
| **Wendy Snowden**（母）、**Jessica**（姉） | 家族 | — | — | 公的発言はほとんどない。登場させないか、匿名化を推奨 |

### ジャーナリスト

| 人物 | 役割 | 性格・話し方の手がかり | 何をいつ知ったか | センシティビティ |
|---|---|---|---|---|
| **Glenn Greenwald** | 当時ガーディアンのコラムニスト（リオ在住）。元弁護士 | 論争好きで早口、権力批判が鋭い。歯に衣着せない | 2012年12月に “Cincinnatus” からPGPの導入を求められたが放置した。2013年5月にPoitras経由で接触し、6/1に香港へ向かった（6/2到着）。6/3頃（HKT）、Miraで初対面。合図はルービックキューブ【確定（No Place to Hide）】 | 存命。現在は政治的に論争の多い人物。夫ミランダは2023年に死去 |
| **Laura Poitras** | ドキュメンタリー監督。最初の接触相手 | 寡黙で観察者、極度に慎重。カメラ越しの静けさ | 2013年1月から “Citizenfour” と暗号メールを交わす。5/21頃、約8GB・5万点超の「Pandora」アーカイブを受け取る【主張（Gellman/Electrospaces）】 | 存命。*Citizenfour* の映像・構図を真似しない（§5） |
| **Ewen MacAskill**（1951生） | ガーディアンの防衛・安全保障担当記者。香港に同行した | ベテランのスコットランド人で、穏やかで実務的。「年長の信用係」。本人確認役として送り込まれた | 6/1以降に香港へ。Greenwald・Poitrasより1日遅れて合流したとされる【要確認】 | 存命。2018年に引退。Stone版ではTom Wilkinsonが演じた |
| **Barton Gellman** | ワシントン・ポスト（当時フリー寄り）。PRISM報道 | 冷静で調査志向。のちに *Dark Mirror*（2020）を書く | 2013年5月にPoitras経由で関与。Snowdenは72時間以内に全文掲載を求めたが、Gellmanは応じなかったとされる【主張（Gellman本）】 | 存命 |
| **Janine Gibson** | ガーディアンUS編集長（ニューヨーク） | 冷静な決断者。政府への事前通知の電話をさばいた | 6/5のVerizon報道を最終判断 | 存命。会話は創作だと明示する |
| **Alan Rusbridger** | ガーディアン編集長（1995–2015） | 知的で控えめな英国紳士。ピアノ愛好家 | 英政府の圧力と7/20の破壊に対応 | 存命 |
| **Micah Lee** | 当時EFFの技術者。のちThe Intercept | 技術的に几帳面 | 2013年1月、Snowdenの依頼でPoitrasの公開鍵を仲介した【確定（Intercept/Micah Lee本人の記事）】【要確認：日付】 | 存命 |
| **Jacob Appelbaum** | Torの開発者。Der Spiegelの記事（ANTカタログ等）の共同執筆者。*Citizenfour* にも登場 | 挑発的な活動家 | 2013年後半以降の報道に参加 | **高センシティビティ。** 2016年に性的不品行の告発を受けTorを辞めた（本人は否定）。登場させるかは慎重に判断し、出す場合も事実に限る |

### 支援者・法律家

| 人物 | 役割 | 手がかり | 時期 | センシティビティ |
|---|---|---|---|---|
| **Robert Tibbo** | カナダ人の法廷弁護士（香港）。難民の代理人 | 正義感が強く、情熱的。6/10早朝の電話で「ベッドから飛び起きた」 | 6/10〜6/23。匿う場所の設計 | 存命。2017年頃、圧力を受けて香港を離れたと報じられた【要確認】 |
| **Jonathan Man（文氏）** | 事務弁護士（何俊仁の事務所の所属とSCMPは報道）。Tibboの「instructing solicitor」 | ほとんど無名の実務家 | ホテルからの移動、6/23空港への付き添い | **存命の私人に近い。** 公開情報が少ないため、モデル化（名前の変更）を推奨 |
| **Albert Ho（何俊仁）** | 民主党の立法会議員・弁護士 | 「仲介者」発言 | 6/18頃の夕食、出国前の調整 | 香港の政治情勢（2020年代に国家安全関連で逮捕・収監）に配慮する【要確認】 |
| **Vanessa Mae Rodel** | フィリピン出身の難民。娘Keana | 自宅を提供した「Snowden's angels」 | 6/10〜 | 2019-03にカナダへ（モントリオール）。存命 |
| **Supun Thilina Kellapatha & Nadeeka Dilrukshi Nonis** | スリランカ出身の夫婦（子どもSethumdi, Dinath） | 狭いアパートでの受け入れ | 6/10〜 | 2021-09にカナダ着。子どもは未成年だったので、**子どもは描かないか匿名化する** |
| **Ajith Pushpakumara** | スリランカ出身の元兵士の難民 | — | 6/10〜 | カナダへの移住時期は【要確認】 |
| **Sarah Harrison** | WikiLeaks編集者（英） | 冷静で強い意志。Assangeの側近 | 6/23から同行し、8/1の空港出発、その後11月頃までモスクワに滞在 | 存命。ベルリンで事実上の亡命生活。2015年にWilly Brandt賞 |
| **Julian Assange** | WikiLeaks創設者（当時は在ロンドンのエクアドル大使館に籠城） | 尊大でカリスマ的。遠隔の司令塔 | 6月中旬以降、脱出ルートとエクアドルの書類に関与 | 存命。2024年に司法取引で釈放されオーストラリアへ。評価が割れる人物 |
| **Anatoly Kucherena** | ロシアの弁護士（2013年7月〜）。内務省の公的評議会議長 | 官製的で如才ない。Snowdenを題材にした小説 *Time of the Octopus*（2015）の権利をStoneが取得 | 7月〜 | 存命。「クレムリンに近い」との評がある |
| **Ben Wizner** | ACLUの弁護士。米国での法的代理人 | 穏やかで論理的。SXSW 2014でSnowdenの対談を司会 | 2013年夏〜 | 存命 |

### 政府側

| 人物 | 役割 | 手がかり | センシティビティ |
|---|---|---|---|
| **James Clapper** | 国家情報長官（DNI） | 2013-03-12、ワイデン上院議員の「数百万人のデータを収集しているか」に “No, sir... Not wittingly.” と答えた。6/9（NBC）で “least untruthful” と弁明し、7月に謝罪【確定】S32 | 存命 |
| **Keith Alexander** | NSA長官（2005–2014） | “collect it all” の方針とされる【主張（報道）】。スタートレックの艦橋を模した「Information Dominance Center」の逸話【要確認】。2013年のBlack Hatで野次を浴びた | 存命 |
| **Michael Hayden / Mike Rogers** | 元長官 / 下院情報委員長 | キル・リスト冗談（2013-10-03） | 存命 |

### 関係図（mermaid）

```mermaid
graph LR
  ES[Edward Snowden]
  LM[Lindsay Mills]
  LS[Lonnie Snowden]
  GG[Glenn Greenwald]
  DM[David Miranda]
  LP[Laura Poitras]
  EM[Ewen MacAskill]
  BG[Barton Gellman]
  JG[Janine Gibson]
  AR[Alan Rusbridger]
  ML[Micah Lee]
  JA[Jacob Appelbaum]
  RT[Robert Tibbo]
  JM[Jonathan Man]
  AH[Albert Ho]
  REF[難民家族: Rodel / Supun & Nadeeka / Ajith]
  SH[Sarah Harrison]
  JAS[Julian Assange]
  AK[Anatoly Kucherena]
  BW[Ben Wizner]
  NSA[NSA / Q Group]
  FBI[FBI]
  DOJ[DOJ]
  JC[James Clapper]
  KA[Keith Alexander]
  GCHQ[GCHQ / 英政府]
  HK[香港政府]

  ES -- 恋人/妻 --> LM
  ES -- 父 --> LS
  ES -- "Citizenfour 暗号メール" --> LP
  ES -- "Cincinnatus" --> GG
  ES -- "Verax" --> BG
  ML -- 公開鍵の仲介 --> LP
  LP -- 同行 --> GG
  EM -- 同行・本人確認 --> GG
  JG -- 編集判断 --> GG
  AR -- 編集長 --> JG
  GG -- パートナー --> DM
  LP -- 資料を託す --> DM
  JA -- Spiegel報道 --> LP
  RT -- 法的助言 --> ES
  JM -- 移動の付き添い --> ES
  AH -- 出国調整 --> ES
  RT -- 依頼人 --> REF
  REF -- 匿う --> ES
  JAS -- 派遣 --> SH
  SH -- 同行 HK→MOW --> ES
  AK -- ロシアでの代理人 --> ES
  BW -- 米国での代理人 --> ES
  NSA -- 捜索・聴取 --> LM
  FBI -- 訪問 6/10 --> LS
  DOJ -- 起訴 6/14 --> ES
  DOJ -- 仮逮捕請求 --> HK
  HK -- 出国容認 6/23 --> ES
  GCHQ -- HDD破壊 7/20 --> AR
  GCHQ -- ヒースロー拘束 8/18 --> DM
  JC -- 監督 --> NSA
  KA -- 長官 --> NSA
```

---

## 3. 監視プログラム（パズル素材）

| 名称 | 概要 | 初報（現地 → JST） | 有名なスライド/フレーズ | 区分 |
|---|---|---|---|---|
| **Verizon order / Section 215** | FISA裁判所の命令（2013-04-25付）。Verizonの全通話メタデータ（番号・時刻・長さ。内容は含まない）を毎日提出させるもの。愛国者法215条が根拠 | 2013-06-05 Guardian（EDT）→ 6/6 JST | 命令文書そのもの（“TOP SECRET//SI//NOFORN” の書式） | 【確定】S7 |
| **PRISM** | FISA 702条にもとづき、大手IT企業9社（Microsoft 2007, Yahoo 2008, Google/Facebook/PalTalk 2009, YouTube 2010, Skype/AOL 2011, Apple 2012）から特定対象のデータを取得。年間コストは約2,000万ドル | 2013-06-06 WaPo/Guardian（EDT）→ 6/7 JST | 41枚のスライド。“Collection directly from the servers of these U.S. Service Providers”、企業ロゴ、参加開始時期を示す年表 | 【確定】（企業は「直接アクセス」を否定） |
| **PPD-20** | 大統領政策指令20（2012年10月）。攻撃的サイバー作戦（OCEO）の標的リスト作成を指示 | 2013-06-07 Guardian【要確認】 | — | 【確定（文書）】 |
| **Boundless Informant** | 収集量を国別にヒートマップで表示するNSA内部ツール。2013年3月の30日間に、全世界から約970億件（数値は報道による）を集めていた | 2013-06-08 Guardian | 世界地図のヒートマップ（緑→黄→赤。イラン・パキスタンが赤） | 【確定】 |
| **Tempora** | GCHQ（英）。海底ケーブルを流れるデータを一時的に大量保存（内容は約3日、メタデータは約30日） | 2013-06-21 Guardian【要確認】 | “Mastering the Internet” | 【確定】 |
| **XKEYSCORE** | 分析官が検索フォームで電子メール・チャット・閲覧履歴を検索できるシステム。NSA自身が “widest reaching” と呼ぶ | 2013-07-31 Guardian | 検索画面のスクリーンショット、「Plug-ins」表 | 【確定】S33。2013年4月の文書によれば、**日本の情報本部（DFS）にもXKEYSCOREが提供されていた**（Intercept 2017-04-24）S34 |
| **Bullrun**（英側はEdgehill） | 暗号を破る・弱めるための計画。標準規格への働きかけ、企業との協力など。年間2億5,000万ドル規模 | 2013-09-05 Guardian/NYT/ProPublica【要確認】 | 南北戦争の戦いにちなむ命名 | 【確定】 |
| **MUSCULAR** | NSAとGCHQがGoogle/Yahooのデータセンター間の非暗号化リンクに侵入（英国内のアクセス点、DS-200B） | 2013-10-30 WaPo | 手書きのスケッチ “SSL added and removed here! :)” | 【確定】S35 |
| **TAO（Tailored Access Operations）/ ANTカタログ** | NSAの精鋭ハッキング部門。ANTカタログは通販カタログ風の盗聴機器一覧（COTTONMOUTHなど） | 2013-12-29 Der Spiegel（Appelbaumら）【要確認】 | 製品カタログ風のページ | 【確定（文書）】。**ANTカタログとメルケル首相の携帯盗聴記録はSnowden文書ではない「第二の情報源」の可能性が指摘されている**（Electrospaces）S36 |

### 日本関連（日本の観客向けフック）

- **Intercept（2017-04-24）「Japan Made Secret Deals with the NSA」**【確定（文書報道）】S34
  - 横田基地にNSAのEngineering Support Facility（監視用アンテナの製造・修理）。2004年の新棟（660万ドル）はほぼ日本の負担
  - 三沢の「LADYLOVE」。2009年3月時点で16基の衛星上の8,000超の信号を監視
  - 沖縄キャンプ・ハンセンの「STAKECLAIM」。約5億ドルを日本が全額負担したとされ、ハワイから遠隔運用
  - 日本の負担は計5億ドル超
  - 2010年7月、米国の裁判所命令で日本の官僚と日本銀行が監視対象に
- 2016年6月（土曜）、スノーデンは東京のシンポジウムにビデオで出演した。日本でも米国による大量監視が行われていると警告し、横田での仕事は “establish the pattern of life of any individuals” だったと語った【確定（Japan Times）】S37
- ※WikiLeaksの「Target Tokyo」（2015年7月）はSnowden文書**ではない**ので混同しないこと

---

## 4. 前歴（フラッシュバック素材）

| 時期 | 場所・職 | 内容 | 区分 |
|---|---|---|---|
| 1983-06-21 | ノースカロライナ州エリザベスシティ生まれ。のちメリーランド州 | 母はメリーランド連邦地裁の職員。父は沿岸警備隊 | 【確定】 |
| 2004-05〜09 | 米陸軍（特殊部隊候補「18X」） | 訓練中の事故で両脚を負傷（回想録では疲労骨折）し、除隊。「イラクで人々を解放したかった」と語る | 【確定（入隊・除隊）/主張（動機）】 |
| 2005 | メリーランド大学 **CASL（Center for Advanced Study of Language）** の警備員（NSA関連施設） | 初めての機密クリアランス | 【確定】 |
| 2006 | CIA入局（IT技術者） | — | 【確定】S2 |
| 2007-03〜2009-02 | **CIAジュネーブ**（外交官の身分） | 国連代表部の通信担当。回想録には、工作員が銀行員を酒に酔わせて取り込む話など、幻滅の逸話がある | 【確定（赴任）/主張（逸話）】 |
| 2009〜2011 | **Dell社員としてNSAの日本拠点（横田基地、東京都福生市周辺）** | バックアップ・システム **EPICSHELTER** を設計したと回想録で述べている。日本語を学び、リンジーが一時日本に来た。中国の監視能力に関する機密講義の準備をきっかけに疑問を深め、STELLARWINDのIG報告（機密版）を読んだ、とする | 【確定（日本勤務）/主張（EPICSHELTER・心境）】S2, S37 |
| 2011〜2012-03 | Dell、メリーランド。CIA担当の営業技術者 | — | 【確定】 |
| 2012-03〜2013-03 | Dell、ハワイ **Kunia**（NSAの地下施設「トンネル」）。SharePointの管理者 | 文書収集の舞台 | 【確定】S36 |
| 2013-03〜05 | Booz Allen Hamilton、同じくハワイ（分析職） | 給与削減を受け入れて転職。本人は香港のSCMPに「アクセスのため」と語ったと報じられた | 【確定/主張】 |

> **日本パートの演出案:** 横田の基地ゲート、福生の街、日本語学習ノート、EPICSHELTERの設計図（抽象化したもの）。「日本で初めて全体像に気づいた」という回想録の主張を、本人の主張として示す。日本の実在職員は登場させない。

---

## 5. 法的・倫理的配慮

### 5.1 米国

- **名誉毀損:** スノーデン、クラッパーらは公人なので、「現実の悪意（actual malice）」基準（NYT v. Sullivan, 1964）が適用される。虚偽だと知りながら事実のように描くと責任を問われうる。**難民家族、リンジー、ジョナサン・マンは私人寄り**で保護が厚い。
- **フォルス・ライト（虚偽の印象）:** 実名の人物に「言っていない台詞」を言わせると、主張の根拠になりうる。「創作の会話を含む」と明示し、事実の改変は筋書きに必要な範囲にとどめる。
- **パブリシティ権:** カリフォルニア州のComedy III（2001）の「変容的利用」テスト。
  - Hart v. EA（3rd Cir. 2013）とKeller（9th Cir. 2013）では、スポーツ選手のリアルな再現は変容的でないとされた。
  - **Noriega v. Activision（LA上級裁判所, 2014-10）** では、*Call of Duty: Black Ops II* にノリエガ元将軍を登場させた件で訴えが退けられた（反SLAPP、変容的利用）。S38
  - **de Havilland v. FX Networks（加州控訴裁判所, 2018-03-26）** では、実在人物を描くドキュメンタリー・ドラマは表現の自由で保護されるとされた。S39
  - 物語の中で人物を描くのは強く保護されるが、**パッケージ・広告で顔写真を販促に使うのはリスクが高い**。
- **機密文書の画像:** 米政府の著作物は著作権の対象外（17 U.S.C. §105）。ただし**GCHQの文書は英国王室著作権（Crown copyright）**。報道スライドを使う場合も報道機関の組版やデザインはコピーせず、**自作で再構成する**。
- **NSAの名称・紋章:** 50 U.S.C. §3613により、公認を装う使い方は禁止されている。ロゴ・紋章は使わない【要確認：条文番号】。
- **回想録の扱い:** 米政府が民事訴訟で *Permanent Record* の収益を没収した（2019〜2020年）。引用は短くし、ライセンスなしの長い転載はしない。

### 5.2 日本

- **名誉毀損:** 刑法230条（死者は虚偽の場合に限る）、民法709・710・723条。公共性・公益目的・真実性（または真実と信じる相当の理由）があれば免責される。
- **プライバシー:** 「宴のあと」事件（東京地裁1964）は、モデル小説によるプライバシー侵害を認めた。「石に泳ぐ魚」事件（最高裁2002）は、モデル小説の出版差止めを認めた。**私人の実在人物をモデルにする場合、容貌の特徴や病歴などを具体的に書かない。**
- **パブリシティ権:** ピンク・レディー事件（最高裁2012-02-02）は、侵害を「専ら顧客吸引力の利用を目的とする」場合に限り、3つの類型を示した。①肖像それ自体を鑑賞対象とする商品、②商品を差別化する目的での使用、③広告としての使用。**物語の中で描くことは原則として該当しにくい**が、肖像を広告やグッズに使うと③に近づく。S40
- **推奨:** 実写の顔写真やそっくりの3Dモデルは使わない。様式化したアートにする。冒頭に「実話に基づくフィクション。会話の一部は創作」と表示し、出典リストを同梱する。**私人（難民家族とその子ども、リンジーの私生活、香港の事務弁護士）は仮名・合成人物にする**ことを検討する。

### 5.3 既存作品（模倣を避けるもの）

| 作品 | 内容 | 避けるべき「型」 |
|---|---|---|
| ***Citizenfour***（Laura Poitras, 2014。2015-02-22アカデミー長編ドキュメンタリー賞） | Miraでの8日間の実録 | ホテル室内の構図。枕を頭にかぶる、毛布をかぶってパスワードを入力する、といった象徴的なショットをそのまま再現しない（事実として言及するのはよいが、カメラワークを真似しない） |
| ***Snowden***（Oliver Stone, 2016。米公開9/16、日本公開『スノーデン』2017-01）。原作はHarding *The Snowden Files* とKucherena *Time of the Octopus*。主演Joseph Gordon-Levitt、Shailene Woodley | 創作要素あり：**ルービックキューブにSDカードを隠して持ち出す場面は創作**（実際のルービックキューブは香港での目印）【確定（Greenwald本）/創作は広く指摘】 | キューブに隠す演出、「ドローン攻撃を見て決意」型の演出、Stone版の台詞 |
| *Terminal F*（2015 ドキュメンタリー、John Goetz/Poul-Erik Heilbuth）【要確認】 | シェレメチェヴォの話 | — |
| ゲーム: **Need to Know**（Monomyth Games, 豪, 2016〜） | 架空の「Department of Liberty」で、監視するか漏らすかを選ぶ | 架空の官庁で選択肢を分岐させる構造 |
| ゲーム: **Top Secret**（James Long, 英, Kickstarter 2015） | メールで進めるゲーム。NSA側としてPGPを使い漏洩者を追う | メール形式のPGPパズル |
| ゲーム: **Data Dealer**（Cuteacute, ウィーン, 2013）、**Snowden's Leak: The Game**（Newgrounds, 2013）、**Snowden Run 3D**（2013）、*Orwell*（Osmotic Studios, 2016） | 監視シミュレーションやパロディ | 監視画面UIのパズル（Orwell型）と差別化する |
| 書籍（日本）: 『スノーデン 日本への警告』（集英社新書, 2017）、小笠原みどりの単独インタビュー（2016）【要確認】 | — | 日本の観客は既に知っている可能性が高い |

S41, S42, S43, S44

---

## 6. ゲームに使える細部（Game-usable details）

1. **ルービックキューブ（実話）:** Greenwaldたちとの初対面の目印。Miraのレストラン近くで「ここのレストランは何時に開く？」と問い、決められた答えを返すやりとり【確定（No Place to Hide）。文言は要確認】。Stone版の「キューブにSDカードを隠す」演出とははっきり区別して使う。
2. **Room 1014（Mira）:** 枕で扉の隙間をふさぐ。ルームサービスを避ける。監視を警戒して、パスワード入力時は毛布（本人は “magic mantle of power” と呼んだ）をかぶる【確定（Citizenfour）】。カメラワークを真似せず、プレイヤーの操作として表現する。
3. **3つの偽名:** Cincinnatus / Citizenfour / Verax。相手ごとに使い分ける信頼構築パズルに使える。
4. **6/10 正午のチェックアウト → 難民の家:** 地図上を移動し、CCTVを避けるステルス区間。ティボの条件は「カメラのない、信頼できる場所」。
5. **6/18頃の夕食（ピザ・フライドチキン・ソーセージ・ペプシ）:** 法律相談の会話イベント。
6. **香港政府の書類不備（ミドルネームの誤記）:** 「書類の誤り」を探す、引渡し請求書類のパズル。米側は誤りを否定しているので、両論を示す。
7. **SU150の空席（6/24）:** 記者の群れの視点の幕間。“He ain't here.”
8. **シェレメチェヴォ乗継エリアの40日:** パスポートがなく、国境の手前にいる状態。ハリソンとの会話、亡命申請のリスト。
9. **モラレス機（7/2–3, ウィーン）:** 追跡側の誤認を描く外交パニックのムービー。
10. **ガーディアン地下（7/20）:** アングルグラインダーとドリル。“We can call off the black helicopters.” 編集側の分岐パート。
11. **ヒースロー9時間（8/18）:** ミランダの取調室。Schedule 7の「9時間」をタイマーとして使う。
12. **Clapperの “Not wittingly.”（2013-03-12）:** プロローグで、テレビに映る議会証言として使う。
13. **Boundless Informantのヒートマップ:** 色で国を当てるパズル。
14. **MUSCULARの手書きスマイル “SSL added and removed here! :)”:** 図の中から「抜け穴」を探すパズル。
15. **日本:** 横田・三沢（LADYLOVE）・沖縄（STAKECLAIM）の地図。「日本は5億ドル超を負担」。日本語ローカライズでの見せ場になる。
16. **追跡側の3段階（不在 → 疑い → 確定）:** Q GroupやFBIの視点の章立てに使える（人物は架空にする）。
17. **脅しの言葉:** BuzzFeedの匿名発言は「匿名の当局者の発言として報道された」と明示し、実名の人物には言わせない。

---

## 7. 確定／主張／噂 早見表

| 項目 | 区分 |
|---|---|
| 6/14 告訴、6/21 報道、罪状3つ | 確定 |
| 6/23 香港の声明と出国 | 確定 |
| NSAが5月下旬から捜索していた | 主張（匿名） |
| 6/6頃の自宅捜索 | 主張（回想録/Wikipedia）。細部は要確認 |
| 6/10 FBIが父を訪問 | 確定 |
| Mira連泊（5/21〜6/10） | 主張（Greenwald、ホテル記録を根拠とする） |
| 空白の11日間説 | 噂・反証あり |
| 150万件の持ち出し | 主張（HPSCI）。異論多数 |
| ロシア情報機関との接触 | 主張（HPSCI）。本人は否定 |
| 中国によるPCデータ吸い出し | 噂 |
| Sunday Timesの「工作員退避」報道 | 噂（批判あり） |
| BuzzFeedの殺害発言 | 確定（報道として）／発言者は匿名 |
| ANTカタログ・メルケル携帯の出所 | Snowden以外の可能性（推測） |

---

## 8. 出典（URL）

- S2 NBC News, "Edward Snowden: A Timeline" https://www.nbcnews.com/feature/edward-snowden-interview/edward-snowden-timeline-n114871
- S3 Wikipedia, "Lindsay Mills" https://en.wikipedia.org/wiki/Lindsay_Mills
- S4 Washington Free Beacon（Reuters引用）"Feds Hunted for Snowden in Days Before NSA Programs Went Public" https://freebeacon.com/politics/feds-hunted-for-snowden-in-days-before-nsa-programs-went-public/
- S5 Daily Beast, "Inside the 'Q Group,' the Directorate Hunting Down Edward Snowden" https://thedailybeast.com/inside-the-q-group-the-directorate-hunting-down-edward-snowden
- S6 TPM, "Report: Snowden Was Immediately Identified As Leading Suspect" https://talkingpointsmemo.com/livewire/report-snowden-was-immediately-identified-as-leading-suspect-after-first-nsa-disclosure
- S7 CSMonitor, "NSA revelations: A timeline" https://csmonitor.com/USA/2013/1016/NSA-revelations-A-timeline-of-what-s-come-out-since-Snowden-leaks-began
- S8 CBS Philadelphia, "FBI Visits NSA Leaker's Dad" https://www.cbsnews.com/philadelphia/news/fbi-visits-nsa-leakers-dad-stepmother-in-upper-macungie-township
- S9 Moscow Times, "Snowden's Father Rejects FBI Offer to Visit Son" https://www.themoscowtimes.com/2013/07/31/snowdens-father-rejects-fbi-offer-to-visit-son-a26321
- S10 US DOJ, "Justice Department Statement on the Request to Hong Kong for Edward Snowden's Provisional Arrest" https://www.justice.gov/opa/pr/justice-department-statement-request-hong-kong-edward-snowden-s-provisional-arrest
- S11 CBS News, "U.S. files espionage charges against NSA leaker" https://www.cbsnews.com/news/us-files-espionage-charges-against-nsa-leaker / CSMonitor https://www.csmonitor.com//USA/2013/0621/Federal-prosecutors-charge-Edward-Snowden-over-NSA-leaks
- S12 Wikipedia, "Permanent Record (autobiography)" https://en.wikipedia.org/wiki/Permanent_Record_(autobiography)
- S13 The Intercept (Greenwald, 2017-03-21) https://theintercept.com/2017/03/21/newly-obtained-documents-prove-key-claim-of-snowdens-accusers-is-a-fraud/
- S14 HKSAR Government statement (2013-06-23) https://www.info.gov.hk/gia/general/201306/23/P201306230476.htm
- S15 Global Voices, "US Got Snowden's Name Wrong on Extradition Papers" https://globalvoices.org/2013/06/26/us-got-snowdens-name-wrong-on-extradition-papers-hong-kong-says/
- S16 TPM, "Snowden checked out of Hong Kong hotel Monday" https://talkingpointsmemo.com/livewire/report-edward-snowden-checked-out-of-hong-kong-hotel-monday
- S17 t-online, Interview with Robert Tibbo https://www.t-online.de/digital/aktuelles/id_83412978/how-snowden-escaped-from-hong-kong-and-why-he-wants-to-leave-russia.html
- S18 SCMP, "Snowden's last 72 hours in Hong Kong" https://www.scmp.com/news/hong-kong/article/1268168/snowdens-last-72-hours-hong-kong-dramatic-events-prompted
- S19 Wikipedia, "Sarah Harrison (journalist)" https://en.wikipedia.org/wiki/Sarah_Harrison_(journalist)
- S20 Yahoo News, "The Snowden Moscow Airport Stakeout Continues" https://www.yahoo.com/news/snowden-moscow-airport-stakeout-continues-111028998.html
- S21 ABC News, "Obama Not 'Scrambling Jets to Get a 29-Year-Old Hacker'" https://abcnews.go.com/blogs/politics/2013/06/obama-not-scrambling-jets-to-get-a-29-year-old-hacker-named-snowden
- S22 Al Jazeera, "Outrage over Morales' plane diversion" https://www.aljazeera.com/news/2013/7/3/outrage-over-morales-plane-diversion
- S23 NPR, "Guardian Editor: U.K. Govt. Destroyed Hard Drives" https://www.npr.org/sections/thetwo-way/2013/08/19/213605067/guardian-editor-u-k-govt-destroyed-hard-drives-with-nsa-leaks
- S24 NPR transcript https://www.npr.org/transcripts/213902174 / HuffPost UK https://huffingtonpost.co.uk/amp/entry/rusbridger-snowden-greenw_n_3783558
- S25 Press Gazette, "Guardian releases video of editors destroying Snowden files" https://pressgazette.co.uk/publishers/nationals/guardian-releases-video-of-editors-destroying-snowden-files/
- S26 NPR, "U.K. Detains Partner Of Journalist Who Talked With Snowden" https://www.npr.org/2013/08/19/213578230/u-k-detains-partner-of-journalist-who-talked-with-snowden
- S27 Wikipedia, "David Miranda (politician)" https://en.wikipedia.org/wiki/David_Miranda_(politician)
- S28 BuzzFeed（UNT web archive）"America's Spies Want Edward Snowden Dead" https://webarchive.library.unt.edu/web/20140122213759/http://www.buzzfeed.com/bennyjohnson/americas-spies-want-edward-snowden-dead / Reason https://reason.com/2014/01/17/us-intelligence-workers-want-snowden-to/
- S28b SCMP, "Edward Snowden fears for his life, says Russian lawyer" https://www.scmp.com/news/world/article/1410740/edward-snowden-fears-his-life-says-russian-lawyer
- S29 Reason, "Ex-NSA Head Jokes About Putting Snowden on Kill List" https://reason.com/2013/10/03/ex-nsa-head-jokes-about-putting-snowden
- S30 HPSCI 報告書（PDF）https://irp.fas.org/congress/2016_rpt/hpsci-snowden.pdf / プレス https://intelligence.house.gov/2016/12/22/intel-committee-releases-declassified-snowden-report/
- S31 CNBC, "Congress calls Edward Snowden a liar in new report" https://www.cnbc.com/2016/12/22/congress-calls-edward-snowden-a-liar-in-new-report.html
- S32 NPR, "Clapper Apologizes For Answer On NSA's Data Collection" https://www.npr.org/sections/thetwo-way/2013/07/02/198118060/clapper-apologizes-for-answer-on-nsas-data-collection / PolitiFact https://politifact.com/article/2014/mar/11/james-clappers-testimony-one-year-later/
- S33 Nextgov, "Everything We Learned From Edward Snowden in 2013" https://www.nextgov.com/cio-briefing/2013/12/everything-we-learned-edward-snowden-2013/76106/
- S34 The Intercept, "Japan Made Secret Deals with the NSA" (2017-04-24) https://theintercept.com/2017/04/24/japans-sec
- S35 Wikipedia timeline https://en.wikipedia.org/wiki/Timeline_of_global_surveillance_disclosures_(2013%E2%80%93present)
- S36 Electrospaces, "On the 10th anniversary of the Snowden revelations" https://www.electrospaces.net/2023/06/on-10th-anniversary-of-snowden.html
- S37 Japan Times, "NSA whistleblower Snowden says U.S. government carrying out mass surveillance in Japan" https://japantimes.co.jp/news/2016/06/04/national/nsa-whistleblower-snowden-says-u-s-government-carrying-out-mass-surveillance-in-japan
- S38 Davis Wright Tremaine, Noriega v. Activision https://www.dwt.com/blogs/media-law-monitor/2014/11/transformative-use-of-notorious-dictators-name-and
- S39 EFF, "First Amendment and FX Triumph in Feud Right of Publicity Case" https://www.eff.org/deeplinks/2018/03/first-amendment-and-fx-triumph-feud-right-publicity-case
- S40 最高裁 ピンク・レディー事件判決（PDF）https://www.courts.go.jp/app/files/hanrei_jp/957/081957_hanrei.pdf / BUSINESS LAWYERS https://www.businesslawyers.jp/practices/1480
- S41 NBC News, "Two video games about Edward Snowden" https://www.nbcnews.com/tech/video-games/yes-already-two-video-games-about-edward-snowden-stealthy-data-f6C10508739
- S42 Washington Times, "Edward Snowden inspires spying video game" (Need to Know) https://m.washingtontimes.com/news/2016/feb/12/edward-snowden-inspires-spying-video-game/
- S43 Motherboard, "Track Edward Snowden and learn PGP encryption in this email-based game" https://motherboard.vice.com/read/track-edward-snowden-and-learn-pgp-encryption-in-this-email-based-game
- S44 SCMP, "Oliver Stone buys rights to thriller by Edward Snowden's Russian lawyer" https://www.scmp.com/news/world/article/1530404/oliver-stone-buys-rights-thriller-edward-snowdens-russian-lawyer / Wikipedia "Anatoly Kucherena" https://en.wikipedia.org/wiki/Anatoly_Kucherena
- S45 NBC News, "Refugees who sheltered Edward Snowden in Hong Kong are granted asylum in Canada" https://www.nbcnews.com/news/world/refugees-who-sheltered-edward-snowden-hong-kong-are-granted-asylum-n1280431 / NPR (Rodel, 2019) https://www.npr.org/2019/03/26/707016290/hong-kong-refugee-who-sheltered-snowden-granted-asylum-in-canada
- S46 Wikipedia, "Ewen MacAskill" https://en.wikipedia.org/wiki/Ewen_MacAskill

## 9. 未確認・次回確認リスト（TODO）

- [ ] 自宅捜索の正確な日付と、関与したのがNSAかFBIか（Permanent Record第26–28章のリンジーの日記を原典で確認）
- [ ] 告訴状の正式な開示日（6/21の報道 vs. 正式なunseal日）
- [ ] 旅券失効日（6/22か6/23か）、SU213の発着時刻
- [ ] Ajith Pushpakumaraのカナダ到着時期
- [ ] Tibboの現在の居住地と、香港を離れた時期
- [ ] PPD-20、Tempora、Bullrun、ANTカタログの初報日（原典で確認）
- [ ] 50 U.S.C. §3613（NSA名称・紋章の保護）の条文
- [ ] ケリーの “coward” 発言の日付（2014-05-28 NBCか）
- [ ] *Permanent Record* の民事判決の金額
- [ ] ロシア国籍取得日（2022-09-26）
