# 01 フェーズ「Hawaii」(2012年3月〜2013年5月20日)

> 調査メモ(ゲーム制作用)。本文は日本語、固有名詞と引用は英語のまま。
> 信頼度ラベル:
> - **【確認済】** 複数の独立した報道・公文書で裏づけがある
> - **【本人談】** Snowden 本人の証言(主に *Permanent Record* 2019、インタビュー)
> - **【公式】** 米政府・議会の主張(主に HPSCI 2016 報告書、NSA 発表)
> - **【報道】** 匿名情報源に基づく単独報道
> - **【未確認/噂】** 裏づけが弱い、または出典が特定できない
>
> 時刻: ハワイ標準時 HST = UTC−10(夏時間なし)。**JST = HST + 19時間**。ワシントン(2013年3月10日以降)EDT = UTC−4 なので **JST = EDT + 13時間**。香港 HKT = UTC+8 なので **JST = HKT + 1時間**。
>
> 調査上の制約: HPSCI 報告書の全文 PDF(irp.fas.org)は取得できなかった。そのため HPSCI の記述は AFIO ミラーの要約版、HPSCI ハイライト版、electrospaces.net の書評にある引用で確認している。*Permanent Record* の Hawaii 章は書評・要約経由で、原文を通読したわけではない。章タイトルとページ番号は electrospaces の引用による。

---

## 1. 概要(3行)

1. 2012年3月末、Dell の契約要員として Oahu 島の NSA Hawaii(Kunia の地下施設「the Tunnel」)に赴任。SharePoint 管理者兼「Office of Information Sharing」のただ1人の担当者となり、自動の読み物掲示板「Heartbeat」を作った。本人によれば、のちに公開された文書はほぼすべてこれを通して集めたもの。
2. HPSCI によると、大量ダウンロードは2012年7月〜8月1日ごろに始まっている。古い PC を使う「compatibility」テストを口実に、microSD/miniSD に移して施設外へ持ち出した(本人談)。2012年12月以降は Greenwald、Poitras、Gellman と暗号化通信で接触した。
3. 2013年3月30日ごろ Booz Allen に転職(NTOC、infrastructure analyst、XKEYSCORE を利用)。5月、てんかん治療を理由に休暇を取り、恋人 Lindsay Mills には「出張」と伝えて **2013年5月20日に香港へ出発**した。

---

## 2. 場所: Kunia Regional SIGINT Operations Center(「the Tunnel」)

- **【確認済】** 第二次世界大戦中(1942〜44年ごろ)、Oahu 島中央部 Kunia のパイナップル畑の下に、爆撃に耐える航空機組立工場として造られた地下施設。のちに海軍・NSA の Kunia Regional SIGINT Operations Center(KRSOC)となった。
- **【確認済】** NSA Hawaii の大半は2012年初め、Wahiawa 近くに新しく建った **Joseph J. Rochefort Building** へ移った。それでも Snowden を含む技術支援要員は Tunnel に残った(electrospaces、*Permanent Record*)。
- **【本人談】** 自転車で通える距離だった(Maryland 時代のように運転しなくてよい。てんかんのため運転を避けたかった)。
- **【本人談】** 地下に入るには長いトンネル状の通路を下る。窓はなく、空調が強くて寒い。
- ビジュアル(公開写真に基づく): 赤土の斜面と緑の芝生の丘に、四角い入口棟と通気塔がある。周りは低いパイナップル畑、遠くに Waianae 山脈。内部は蛍光灯、コンクリートの曲面天井、ケーブルラック、仕切りのあるデスク(cubicle)。
- 物理セキュリティ: **【確認済】** 一般論として、NSA 施設は入口でバッジを確認し、私物の電子機器(携帯電話)を持ち込めない。**【本人談】** 出入りのとき警備員が手荷物を見ることはあったが、身体検査は徹底していなかった。**【公式】** HPSCI は、事件後も特権アクセス管理と内部監視の改善が終わっていない(DoD IG)と指摘している。

## 3. Dell 時代(2012年3月〜2013年3月)

| 項目 | 内容 | 信頼度 |
|---|---|---|
| 赴任 | 2012年3月末までに Hawaii へ。Dell の契約で NSA Hawaii に配属 | 確認済 |
| 役職 | SharePoint システム管理者。「Office of Information Sharing」のただ1人の職員。本人は「寝ながらでもできる」閑職と表現(p.214) | 本人談 |
| readboard | NSA の各拠点がニュースや更新を載せるデジタル掲示板(p.220) | 本人談 |
| Heartbeat | 容量制限を注意されたのをきっかけに、文書を集めて同僚と共有する仕組みを上司に提案して承認を得た。NSAnet に加え CIA、FBI、JWICS 系もクロールし、メタデータだけでなく文書本体を取り込んだ。本人は「the perfect cover」と書いている(p.221-222, 256) | 本人談 |
| スクリプト | 自分の業務をスクリプトで自動化した(p.214)。2019年の動画では「some scrapers」を書いたと認めた | 本人談 |
| ダウンロードの道具 | HPSCI によると、大量ダウンロードは2012年8月1日ごろ開始で、**DownThemAll!** と **wget** を使った。本には書かれていない | 公式 |
| 開始時期 | HPSCI ハイライト版は「2012年7月」。6月の口論の2週間後に開始したとする | 公式 |
| 6月の口論 | 2012年6月、ソフト更新をめぐって上司とメールで激しく口論した。数階層上の幹部を CC に加えたため、契約担当官から指揮系統を守らなかったとして叱責された | 公式 |
| 同僚の資格情報 | Reuters(2013年11月)は、最大25人の同僚がパスワード等を渡したと報道。HPSCI(2016)は、数人に資格情報を求め、1人が許可を失って辞職したとする。Snowden は2014年に否定している | 報道/公式/本人は否定 |
| 同僚のドライブ | 管理者権限で同僚の個人ドライブを検索し、人事・昇進の資料もコピーした(HPSCI p.11-12) | 公式 |
| STELLARWIND | 2012年ごろ、近くのチームのために「dirty word search」(機密語の検索)をしていて、STELLARWIND に関する IG 報告書の機密版を見つけた(2019年のポッドキャスト) | 本人談 |
| 研修 | Section 702 の年次研修に落ち、「rigged」(わざと難しくしてある)と不満を言った(HPSCI p.2) | 公式 |

## 4. 持ち出しの方法(物語レベル)

- **【本人談】** 忘れられた一角で古い Dell の PC を見つけ、「compatibility」テスト(古いシステムとの互換性確認)を名目に使った。HPSCI は、この「thin-on-thick」構成を要求したのは2012年8月下旬で、ダウンロード開始から1か月足らず後だったとしている(electrospaces 経由)。
- **【本人談】** ファイルを **mini/micro SD カード**に移した。書き込みが遅く、1枚に最大8時間かかった。カードは**靴下、頬の内側、ポケット**に入れて持ち出した(p.258-259)。
- **【本人談】** **Rubik's Cube**: 同僚や警備員にキューブを配り、自分もいつも持ち歩いていた。本の記述では、カードをキューブの中に隠したのか、警備員の気をそらすのに使っただけなのかがはっきりしない(p.259)。
  - 注: 香港で Greenwald と Poitras に会ったとき、目印にキューブを持っていた【確認済:Greenwald、*Citizenfour*】。別の場面と混同しないこと。
- **【本人談】** 自宅では大容量ドライブに移して多重に暗号化し、机の上に置いたままにした(p.262-263)。
- **【公式】** Booz Allen に移った後も、勤務時間外に Kunia の旧デスクと thin-on-thick 端末へ戻ってデータを持ち出した(HPSCI、electrospaces 経由)。
- **【本人談】** Wired(Bamford、2014年)では、何を持ち出したか NSA に分かるよう「digital bread crumbs」をわざと残したと主張した。NSA が「170万件」と推計したことから、その痕跡は見落とされたと述べている。
- 件数: 【公式】HPSCI は「150万件以上」、国防総省系の推計は「170万件」。【本人談】Snowden は数字を示していない。

## 5. 自宅と私生活(Waipahu/Royal Kunia)

- **【確認済】** 住まいは Oahu 島 Waipahu 地区(Royal Kunia 側)の郊外住宅地にある角地の一戸建て。賃貸。Civil Beat の記述: 淡い水色(light-blue)の外壁、約1,559 sq ft、毛足の長いカーペット、天井ファン。
  - 番地まで出ている報道もあるが、現在の住人に配慮し、ゲームでは**架空の番地**を使うよう推奨する。
- **【確認済】** 近所の人の印象(Civil Beat): 静かで近所付き合いがなく、ブラインドはいつも閉まっていた。Maryland ナンバーの車を見て軍関係者だと思っていた。ガレージには段ボール箱が数十個積まれていた。窓に星条旗のステッカー。黒い郵便受けに手書きで「Snowden」。
- **【確認済】** 大家は売却のため退去を求めていた。事件の報道時には「For Sale」の看板が立ち、家具付きで $555,000 で売り出されていた。
- **【確認済】** **Lindsay Mills**(当時28歳): Waikiki Acrobatic Troupe でポールダンスとエアリアルを演じていた。ブログでは自分を「a world-traveling, pole-dancing super hero」と紹介していた。2013年6月10日に「Adrift」という記事を投稿し、その後まもなくブログをすべて削除した。
- **【本人談】** Lindsay にルアウ(ハワイの宴)へ連れて行かれ、長老から「神々が人間から隠した島々」の創世神話を聞いた。本人はこれを真実探しの比喩として書いている(*Permanent Record*「The Tunnel」章)。
- **【確認済】** 2012年12月11日、Honolulu のアートスペースで **CryptoParty** を共催し、Tor Project の Runa Sandvik と一緒に Tor や暗号化の使い方を一般の人に教えた。Tor の exit relay も運用していた(Wired、Poulsen、2014年5月)。
- **【本人談】** **てんかん**: Hawaii 赴任前の Maryland 時代に発作を起こし、診断を受けた。温暖でゆったりした環境なら症状が和らぐことも、移住を決めた理由の一つだった。

## 6. 「breaking point」とされる出来事

- **【確認済】** **2013年3月12日**、上院情報特別委員会で Ron Wyden 議員が、NSA は数百万人のアメリカ人のデータを何らかの形で集めているかと質問した。DNI James Clapper は「No, sir」「Not wittingly」と答えた。
  - 時刻: 公聴会はワシントンの午前中(EDT)。Hawaii では同日の未明〜早朝(HST 3〜5時台)、**JST では3月12日の夜(22〜24時台)**にあたる。具体的なやり取りの時刻は推定。
- **【本人談】** Wired(2014年)などで、これが「breaking point」だったと語っている。
- **【公式】** HPSCI は、大量ダウンロードがこの証言の約8か月前に始まっていたと指摘し、この説明は後付けだと主張している。
- ゲームでの扱い: 本人の物語と公式の時系列が食い違うため、プレイヤーが両方の見方に触れられる構成が適している。

## 7. Booz Allen への転職(2013年3月30日ごろ〜)

- **【本人談/electrospaces】** 2013年3月30日に勤務開始。役職は infrastructure analyst。勤務先は NSA Hawaii 内の **NTOC**(NSA/CSS Threat Operations Center。ネットワーク防衛とリアルタイム監視を担当)。
  - 本の写真キャプションでは期間が「2013年4月中旬〜5月中旬」となっており、本文と食い違う。
- **【確認済】** 年俸 **$122,000**(Booz Allen 発表、Reuters)。Booz Allen によれば勤務は3か月足らずで、2013年6月10日に解雇された。
- **【報道】** 採用時の審査で履歴書の学歴に「possible discrepancies」が見つかったが、そのまま採用された。Johns Hopkins には受講記録がなかった(Reuters)。
- **【公式】** NSA の別の職に応募したとき、持ち出した文書の中にあった試験の解答を使って合格した(HPSCI p.14)。
- 転職の動機(説明によって異なる):
  - *Permanent Record*: アナリストがシステムを実際にどう使っているか見たかった。XKEYSCORE に関心があった(p.275-277)。
  - SCMP(2013年): NSA がハッキングした機器のリストにアクセスするため。
  - Wired(2014年): 「dual-hat」(兼務)の権限。
  - Greenwald: 生データの保管庫にアクセスするため、減給を受け入れた。
- **【本人談】** XKEYSCORE で、ある人物の通信を追っていたときに、父親の膝の上の幼い男の子が映った映像を見た。この場面が強い印象を残したと書いている(*Permanent Record*)。

## 8. 内部での懸念表明: 2013年4月の OGC メール

- **【確認済/公式】** 2014年5月29日、NSA は Snowden が **2013年4月5日**に法務部門(Office of General Counsel)へ送ったメールを公開した。USSID 18 の研修内容を受けて、Executive Order(大統領令)と法律の優先関係について質問したもの。**4月8日**に OGC の弁護士が返信している。
- **【公式】** NSA と HPSCI の立場: 内容は質問で、不正の告発ではない。ほかに懸念を表明した記録はない。
- **【本人談】** ほかにも複数の場で口頭や文書で懸念を伝えたと主張している(NBC、2014年)。
- 日付は記憶と複数の報道に基づく。最終稿の前に nsa.gov の PDF 原本で確認すること。

## 9. 記者との接触(2012年12月〜2013年5月)

| 日付(現地) | 出来事 | 信頼度 |
|---|---|---|
| 2012年12月1日 | 「**Cincinnatus**」の名で Greenwald にメール。PGP を使うよう求めた。3日後に受信の確認を催促 | 確認済(*No Place to Hide*) |
| 2012年12月〜2013年1月 | 手順書と、合成音声による約10分の動画「PGP for Journalists」を送った。Greenwald は結局設定しなかった | 確認済 |
| 2013年1月11日 | 匿名アカウント(「anon108」)から EFF の Micah Lee に連絡し、Laura Poitras の公開鍵を求めた | 確認済(Intercept 2014) |
| 2013年1月12日 | Lee が Poitras に転送し、Poitras は同日返信 | 確認済 |
| 2013年1月中旬 | 最初は自分の公開鍵を添付し忘れた。その後、「**Citizenfour**」の名で Poitras に最初の暗号化メールを送った | 確認済 |
| 2013年1月28日 | Poitras の新しい鍵のフィンガープリントを Lee がツイート(Snowden が照合するため) | 確認済 |
| 2013年2月ごろ | Poitras を通じて Barton Gellman(Washington Post)が加わった。Snowden の偽名は「**Verax**」(ラテン語で「真実を語る者」) | 確認済(Gellman, *Dark Mirror*) |
| 2013年4月18日ごろ | Greenwald が Rio からニューヨークへ。Yonkers の Marriott で Poitras と会い、情報源のメール(「Still here.」など)を見せられた。「4〜6週間」かかるとの連絡もあった | 確認済 |
| 2013年5月9日/13日 | Poitras が Lee に、Greenwald に Tails を使わせるよう依頼。Lee は Tails 入りの USB を Brazil へ郵送 | 確認済 |
| 2013年5月中旬 | Gellman に PRISM のスライドを渡し、公開を迫った | 確認済 |
| 2013年5月24日 | 香港から Gellman にメール。**PRISM スライド全体を72時間以内に公開する**よう求め、香港で会うよう誘った。Post は公開日を約束しなかった | 確認済(Columbia ケーススタディ) |

- **【本人談】** **wardriving**(車でまわって無線 LAN を探すこと): 自宅や職場の回線を記者との連絡に使わないよう、車にノートPCを載せて Oahu の住宅地をまわり、他人の Wi‑Fi に接続した。Tails(USB から起動する匿名 OS)、Tor、暗号化ボリュームを組み合わせた。
- **【本人談】** 鍵や連絡先は記憶したり分割したりして管理した。具体的な手順は本書の範囲外(物語レベルにとどめる)。

## 10. 出発: 休暇申請、Lindsay へのメモ、香港

- **【公式/確認済】** 2013年5月、上司に**てんかん治療**のため休むと伝えた(HPSCI p.3。Guardian は「2〜3週間の休暇」と報道)。
- **【確認済】** Lindsay には出張(business trip)と伝えた(Wikipedia/*Permanent Record*)。**【本人談】** 仕事で呼ばれたという趣旨のメモを残して家を出た。Lindsay は当時、何も知らされていなかった(*Permanent Record* に収録された Lindsay の日記)。
- **【確認済】** **2013年5月20日**、Honolulu から**香港へ向かい、同日到着**。ノートPC4台と複数の USB/SD を持っていた(*Permanent Record* p.283-285、electrospaces 経由)。
  - 時差に注意: 「5月20日到着(HKT)」であれば、HNL 出発は日付変更線のため HST では5月19日〜20日未明になりうる。出発日を「5月20日(HST)」とする報道と、到着日を指す報道が混在している。
  - **【未確認】** 航空会社、直行便か経由便か(東京経由説など)。信頼できる一次情報は見つからなかった。ゲームでは機内の描写を一般的なものにとどめることを推奨。
  - JST 換算の例: 香港到着が HKT 20日夜なら、JST では20日の深夜。
- **【確認済】** 香港では最初は別の宿に泊まり、のちに Kowloon の The Mira Hotel に移った(次のフェーズで扱う)。

## 11. その後に判明したこと(Hawaii 側)

- **【確認済】** Civil Beat によると、出発の数日前後に**制服警官と私服の2人**が家を訪ね、Snowden の居場所を聞いた。家主は医療目的で Oahu を離れたと答えた。
- **【報道】** 2013年6月6日、NSA の捜査員(Wikipedia の記述。FBI と書く報道もある)が Mills の家を訪れた/捜索した。
- **【本人談/Lindsay 日記】** その後、Lindsay は FBI に繰り返し事情を聞かれ、尾行され、監視された(*Permanent Record* 収録の日記)。
- **【確認済】** 6月5日に Guardian が最初の記事(Verizon 命令)を掲載した。6月9日、Snowden が情報源だと名乗り出て、同じ日に Post も「Verax」を公表した。6月10日、Booz Allen が解雇を発表した。
- **【報道】** Reuters によると、パスワードを渡した疑いのある職員が数人特定され、担当を外された。
- **【公式】** NSA の防諜部門と FBI の合同調査。HPSCI は、事件後に導入された一連の内部脅威対策(二人制の承認、特権アクセスの監査)のうち、2016年時点で4件が未完了と記している。

---

## 12. タイムライン(mermaid)

```mermaid
timeline
    title Snowden — Hawaii フェーズ(現地時刻 HST)
    2012-03 : Dell 契約で NSA Hawaii(Kunia Tunnel)に赴任
            : Office of Information Sharing / SharePoint 管理
    2012-06 : 上司とメールで口論、幹部を CC して叱責される【公式】
    2012-07〜08 : 大量ダウンロード開始(HPSCI:8月1日ごろ、DownThemAll!/wget)
                : Heartbeat が稼働【本人談】
    2012-08下旬 : 古い PC を「compatibility」テスト名目で確保【公式/本人談】
    2012-12-01 : 「Cincinnatus」として Greenwald に PGP を勧めるメール
    2012-12-11 : Honolulu で CryptoParty を共催
    2013-01-11 : Micah Lee 経由で Poitras の鍵を求める
    2013-01中旬 : 「Citizenfour」として Poitras に初の暗号化メール
    2013-02 : Gellman が加わる(偽名 Verax)
    2013-03-12 : Clapper の「No, sir」証言(JST 同日夜)
    2013-03-30 : Booz Allen(NTOC)勤務開始、年俸 $122,000
    2013-04-05 : OGC へ質問メール(4月8日に返信)
    2013-04-18 : Greenwald と Poitras が Yonkers で会う
    2013-05中旬 : てんかんを理由に休暇申請、Gellman に PRISM スライド
    2013-05-20 : Lindsay に「出張」と伝えて香港へ
    2013-05-24 : 香港から Gellman に「72時間以内」の要求
    2013-06-06 : 自宅に NSA/FBI の捜査員が来る
    2013-06-09 : 情報源として名乗り出る / 6月10日 Booz Allen が解雇
```

---

## 13. 判断ポイント(発見されるリスクと、見つかった場合に起こりえたこと)

| # | 場面 | リスク | 発覚した場合に起こりえたこと(推定) |
|---|---|---|---|
| D1 | Heartbeat の提案(2012年) | 普通の利用を超える規模の収集が目立つ | 権限の取り消し、契約解除、内部調査。ただし上司が承認した正規の業務だったため、疑われにくかった |
| D2 | 上司との口論と幹部 CC(2012年6月) | 「扱いにくい職員」として目をつけられる | 監視の強化、異動。HPSCI は CIA 時代にも約7か月で6回の指導記録があったとしており、問題のある職員という評価が積み重なる |
| D3 | 同僚の資格情報を使う(Reuters/HPSCI) | ログの照合で不自然な使い方が発覚 | 即時の調査。実際に、資格情報を渡した側が処分を受けている |
| D4 | SD カードを持って出る(2012〜13年) | 出口での抜き打ち検査、金属探知 | 現行犯での拘束、防諜部門の取り調べ、スパイ防止法による訴追 |
| D5 | wardriving で記者と連絡する | 近所の住民や警察に不審車両として通報される。回線の痕跡 | 身元の特定。記者と接触したことが漏れる |
| D6 | OGC への質問メール(2013年4月) | 内部で「懸念のある職員」と記録される | 実際には定型的な回答で終わった。ゲームでは「正規の手段」を選ぶ分岐として使える |
| D7 | 転職(2013年3月) | 採用審査で学歴の食い違いが出る/新しい職場で監査される | 採用見送り。実際には採用された(Reuters) |
| D8 | 休暇申請と Lindsay への嘘(2013年5月) | 上司が診断書を求める/Lindsay に打ち明ける | 出国前に足止め。Lindsay が共犯として法的リスクを負う |
| D9 | 出国(2013年5月20日) | パスポートの監視(当時はまだ容疑者ではない) | 当時は旅券の失効も告発もなく、普通に出国できた。旅券が失効したのは6月22日 |

---

## 14. ゲームで使える細部

### ビジュアル
- **Kunia Tunnel**: パイナップル畑の赤土、芝生の丘、地上に小さな入口棟。地下は窓のない長い廊下、蛍光灯、強い空調(本人は「寒い」と書いている)、仕切りのあるデスク、黄色や黒のケーブル類、古いベージュ色の PC(「忘れられた一角」)。
- **Rochefort Building**(2012年開設、Wahiawa): ガラスと白い外壁の大きな新しい建物。Tunnel と対照的に描ける。
- **自宅**: 淡い水色の平屋、角地、閉めたブラインド、ガレージの段ボールの山、星条旗ステッカー、黒い郵便受けの手書きの名前、Maryland ナンバーの車。
- **小道具**: Rubik's Cube(複数)、microSD と miniSD のアダプタ、ノートPC(EFF や Tor のステッカーは、香港での撮影で知られる)、USB、Tails の USB、手書きのメモ、ポールダンス用のポール(Lindsay の練習用)、自転車。
- **服装**: Hawaii のオフィスなので Tシャツやポロシャツ、ジーンズ、スニーカー。メガネと短髪。香港では白いシャツ(*Citizenfour*)。
- **天候**: Oahu の5月は乾季の入り口。晴れて貿易風が吹き、夕方ににわか雨がある。最高気温は約28°C。夜は虫の声。

### シーンの種
1. **「Readboard」**: 退屈な業務の画面に、各拠点の掲示板が流れていく。「共有しよう」という提案が承認される。
2. **「Eight hours」**: 遅い SD カードの書き込み進捗バー。周りの足音と警備員の巡回(緊張ゲージ)。
3. **「Cube」**: 出口でキューブを回しながら警備員と雑談する(会話の選択肢で疑いが変化)。
4. **「Wardrive」**: 夜の Waipahu の住宅街。車内で SSID の一覧を見て、信号の強さと人目を天秤にかける。
5. **「No, sir」**: 早朝のリビングで公聴会の中継を見る(HST 早朝 = JST 夜)。
6. **「CryptoParty」**: 2012年12月、小さなアートスペースで一般の人に Tor を教える。表の顔と裏の計画が並ぶ。
7. **「Leave」**: 上司との休暇面談。てんかんは本当の持病でもあるという二重性。
8. **「Note」**: Lindsay への短いメモ。プレイヤーが文面を選ぶ(史実の文面は公開されていないため創作)。
9. **「Departure」**: ホノルル空港の朝。Lindsay の視点(日記)に切り替える演出も可能。

### 言葉・用語(UI やログ用)
- 「Heartbeat」「readboard」「NSAnet」「JWICS」「NTOC」「XKEYSCORE」「USSID 18」「thin-on-thick」「Cincinnatus」「Citizenfour」「Verax」「Tails」「OTR」「PGP」
- 引用(短く、出典つきで): 「the perfect cover」(*Permanent Record*)、「No, sir」「Not wittingly」(Clapper)、「Still here.」(Poitras 宛メール、*No Place to Hide*)

### 創作で補う必要がある部分(史実が不明)
- 自宅の正確な間取り、車の車種、Lindsay へのメモの文面、上司や同僚の実名(多くは非公開。仮名を推奨)、香港行きの便名。

---

## 15. 情報源

**公文書・公式**
- HPSCI, *Review of the Unauthorized Disclosures of Former NSA Contractor Edward Snowden*(2016年9月15日承認、12月22日一部機密解除): https://irp.fas.org/congress/2016_rpt/hpsci-snowden.pdf (全文。今回は取得失敗)/ ミラー https://archive.afio.com/pages/2016_Snowden_Review.pdf / ハイライト https://intelligence.house.gov/UploadedFiles/Snowden_report_highlights.pdf / 議会報告 https://www.congress.gov/114/crpt/hrpt891/CRPT-114hrpt891.pdf
- NSA 公開の Snowden の OGC メール: https://www.nsa.gov/news-features/declassified-documents/media-leaks/assets/files/snowden_email.pdf (未取得。日付は報道で確認)
- NBC「NSA Officials: Snowden Emailed With Question, Not Concern」: https://www.nbcnews.com/feature/edward-snowden-interview/nsa-officials-snowden-emailed-question-not-concern-n118011

**書籍(要約・抜粋経由)**
- Edward Snowden, *Permanent Record*(2019)。electrospaces の書評: https://www.electrospaces.net/2019/12/review-of-snowdens-book-permanent.html / SuperSummary Part 3: https://www.supersummary.com/permanent-record/part-3/ / Wikipedia: https://en.wikipedia.org/wiki/Permanent_Record_(autobiography)
- Glenn Greenwald, *No Place to Hide*(2014)、出版社の公式抜粋: https://static.macmillan.com/static/holt/greenwald/NoPlaceToHide-Excerpt.pdf
- Barton Gellman, *Dark Mirror*(2020)。Columbia Journalism School のケーススタディ「Enter the Post」: https://ccnmtl.columbia.edu/projects/caseconsortium/casestudies/147/casestudy/www/layout/case_id_147_id_1020.html
- Luke Harding, *The Snowden Files*(2014)。今回は直接参照していない。照合が必要

**報道**
- The Intercept, Micah Lee「Ed Snowden Taught Me to Smuggle Secrets」(2014年10月28日): https://theintercept.com/2014/10/28/smuggling-snowden-secrets/
- Honolulu Civil Beat「Paradise Lost」(2013年6月): https://civilbeat.org/2013/06/19246-paradise-lost-the-cost-of-freedom-for-nsa-leaker-edward-snowden/
- Honolulu Civil Beat「The Whistleblower and the Super Hero Pole Dancer」: https://civilbeat.org/2013/06/19257-the-whistleblower-and-the-super-hero-pole-dancer-a-hawaii-love-story/
- Honolulu Star-Advertiser(Wired 2014年の Bamford インタビューの紹介): https://staradvertiser.com/hawaii-news/snowden-says-nsa-missed-clues-he-left-about-data-he-stole-in-hawaii/
- Schneier on Security(Wired の Bamford 記事への言及): https://www.schneier.com/blog/archives/2014/08/new_snowden_int.html
- Reuters(SCMP 転載)「Booz Allen hired Snowden despite discrepancies in his resume」: https://www.scmp.com/news/world/article/1266209/booz-allen-hired-snowden-despite-discrepancies-his-resume
- NPR(Reuters の報道を紹介)「Snowden reportedly used others' login info」: https://www.npr.org/sections/thetwo-way/2013/11/08/243942091/snowden-reportedly-used-others-login-info-to-get-secret-data
- NPR「Booz Allen says it fired NSA leaker Snowden」: https://www.npr.org/sections/thetwo-way/2013/06/11/190658520/booz-allen-says-it-fired-nsa-leaker-snowden-on-monday
- Techdirt / Boing Boing(CryptoParty と Tor relay について、Wired 2014年5月の報道に基づく): https://archive.techdirt.com/articles/20140521/07124327303/snowden-ran-major-tor-exit-relay-hosted-cryptoparty-hawaii-while-waiting-greenwald-to-reply.shtml / https://boingboing.net/2014/05/21/edward-snowden-hosted-a-crypto.html
- Wikipedia「Lindsay Mills」: https://en.wikipedia.org/wiki/Lindsay_Mills
- Hawaii Public Radio「Intelligence in Hawaii older than tourism」(2013年): https://www.hawaiipublicradio.org/general-assignment/2013-06-11/intelligence-in-hawaii-older-than-tourism
- Wikipedia「Hawaii Cryptologic Center」: https://wikipedia.com/wiki/Hawaii_Cryptologic_Center

**映像**
- Laura Poitras, *Citizenfour*(2014)。香港での場面、Rubik's Cube、Lindsay の場面。直接確認したわけではない

### 今後の確認事項
1. HPSCI 全文 PDF で、ダウンロード開始日(7月か8月1日か)、休暇申請の正確な日付、thin-on-thick 要求の日付を確認する。
2. NSA が公開したメール PDF で、4月5日/8日の日付を確認する。
3. 香港行きの航空会社と経路(Harding、*Permanent Record* 原文)。
4. Wired(Bamford 2014)の原文で「breaking point」と「dual-hat」の正確な文脈を確認する。
5. 6月6日に自宅へ来たのが NSA か FBI か(資料によって異なる)。

### 持ち出しの日の勤務（D-034）

[Forbes のハワイ勤務時の同僚取材](https://www.forbes.com/sites/andygreenberg/2013/12/16/an-nsa-coworker-remembers-the-real-edward-snowden-a-genius-among-geniuses/)から、憲法の冊子を机に置いていたという回想を採用。障害報告、同僚との短いやり取り、読み飛ばしと帰宅後の疲労は複数日にわたる勤務を表現する創作。5月1日の時刻はゲーム内の構成。

### D-037　退勤時のキューブ
Edward Snowden, Permanent Record (2019) の警備員とキューブを話題にした回想と、[元同僚の証言](https://www.forbes.com/sites/andygreenberg/2013/12/16/an-nsa-coworker-remembers-the-real-edward-snowden-a-genius-among-geniuses/)を参照。HI8 の呼び止め、台詞、夜の疑念は創作。監視された証拠として扱わない。

ゲルマンとの最初の連絡は5月16日、PRISM資料と掲載条件をめぐるやり取りは出国後。[ゲルマン本人の回想](https://www.washingtonpost.com/magazine/2020/05/11/2013-edward-snowden-leaked-top-secret-national-security-agency-documents-showing-how-us-was-spying-its-citizens-heres-what-happened-next/)を参照。ハワイで概要を送り受領を確認するメールはゲーム用の再構成。[ホノルル空港の案内](https://airports.hawaii.gov/hnl/flights/ticketing-check-in/)を参考にチェックインと保安検査を順に描写。係員との会話は創作。
