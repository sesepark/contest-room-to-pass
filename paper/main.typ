// Room to Pass — manuscript. Every number comes from n.json (work/build/numbers.py).
// compile: typst compile --root .. --input n=<path rel. to this file> --input fig=<dir> main.typ out.pdf
#let n = json(sys.inputs.at("n", default: "../build/n.json"))
#let fig = sys.inputs.at("fig", default: "../fig")
#let blue = rgb("#1F30E0")
#let orange = rgb("#FE7141")
#let sub = rgb("#6B6B6B")
#let surface = rgb("#F3F3F3")

#set document(title: "Room to Pass", author: "Sehwan Park")
#set page(paper: "a4", margin: (x: 20mm, top: 18mm, bottom: 20mm),
  numbering: "1",
  footer: context [
    #set text(8pt, fill: sub)
    Room to Pass — Seoul sidewalk audit #h(1fr) #counter(page).display()
  ],
  background: if n.fixture { rotate(-35deg, text(40pt, fill: rgb(254, 113, 65, 60), weight: 800)[SYNTHETIC TEST DATA \ NOT FOR SUBMISSION]) })
#set text(font: ("Pretendard",), size: 10pt, lang: "en", fill: rgb("#0A0A0A"))
#set par(justify: true, leading: 0.72em, spacing: 1.05em)
#set heading(numbering: none)
#show heading.where(level: 1): it => block(above: 1.6em, below: 0.8em, text(13pt, weight: 700, it.body))
#show heading.where(level: 2): it => block(above: 1.2em, below: 0.6em, text(11pt, weight: 700, fill: blue, it.body))
#show figure.caption: it => align(left, text(8.5pt, fill: sub, it.body))
#set figure(gap: 0.6em)
#show figure: set block(breakable: false)
#set table(stroke: (x, y) => (top: if y <= 1 { 0.6pt } else { 0.3pt + rgb("#D6D6D6") }, bottom: 0.6pt), inset: (x: 5pt, y: 4pt))
#show table: set text(8.5pt)
#show table.cell.where(y: 0): set text(weight: 600)
#let src = text(8pt, fill: sub)[Source: Seoul Metropolitan Government, Sidewalk Statistics (#n.file), KOGL Type 1; author's calculation.]

// ───────────────────────── page 1
#text(9pt, fill: sub, weight: 600)[RESEARCH ARTICLE · URBAN ROBOTICS AND ACCESSIBILITY]
#v(2pt)
#text(21pt, weight: 800)[Room to Pass]
#v(-6pt)
#text(13pt, weight: 600)[How much of Seoul's sidewalk network can a delivery robot share with a wheelchair user? A segment-level audit of Korea's outdoor-robot width rules]
#v(4pt)
#text(10pt)[*Sehwan Park* · College of Liberal Studies (Electrical and Computer Engineering), Seoul National University, Republic of Korea]

#block(fill: surface, inset: (left: 12pt, rest: 10pt), width: 100%, stroke: (left: 3pt + blue))[
  #text(9pt, weight: 700, fill: blue)[KEY TAKEAWAYS]
  #set text(9.5pt)
  - Since 2023, certified robots up to 80 cm wide (1.2 m on sidewalks of 2.5 m or more) may use Korean sidewalks as pedestrians. We checked that rule against the recorded width of #n.n sidewalk segments (#n.total_km km) in Seoul's official inventory of sidewalks on city-managed roads.
  - With 50 cm set aside for poles, trees and street furniture, *#n.pass of the network* leaves room for an 80 cm robot and a 1.2 m wheelchair path side by side. The other *#n.short_km km* cannot hold both at once, and this shortfall is local: it is #n.gu_lo_short of sidewalk length in #n.gu_lo but #n.gu_hi_short in #n.gu_hi.
  - Around the 80 cm limit (with the 50 cm set-aside), making a robot 10 cm narrower adds about *#n.elastic km* of sidewalk with room to pass. Where the rule admits 1.2 m robots (sidewalks of 2.5 m or more), #n.rule_lt_wc of that length leaves less than a wheelchair's 1.2 m beside the robot.
]

#figure(image(fig + "/fig1.svg", width: 100%),
  caption: [*Figure 1.* Share of Seoul's sidewalk length in each class for an 80 cm robot (baseline assumptions, Section III). #src]) <f1>

#text(10pt, weight: 700)[Abstract]
#v(-4pt)
#text(9.5pt)[
In 2023, Korea classified certified outdoor delivery robots as pedestrians and limited their width to 800 mm, or 1,200 mm on sidewalks at least 2,500 mm wide. The rule does not consider whether a wheelchair user can still pass a robot. We applied it to Seoul's official inventory of sidewalks on city-managed roads: #n.n segments covering #n.total_km km, each with a recorded width. We classified each segment as _pass_ (robot and wheelchair fit side by side), _wait_ (both fit, but only one at a time) or _too narrow_ (narrower than at least one of them needs alone), across a grid of robot widths (0.4–1.2 m), wheelchair path widths (0.915, 1.2, 1.5 m) and furniture-zone deductions (0–1.0 m). Under the baseline, #n.pass of sidewalk length is pass-class, #n.wait is wait-class and #n.narrow is too narrow. The remaining #n.short_km km is unevenly spread: the district pass share ranges from #n.gu_lo_s (#n.gu_lo) to #n.gu_hi_s (#n.gu_hi). When the furniture deduction was drawn uniformly from 0–1.0 m and the wheelchair standard was set to 0.915 or 1.2 m with equal chance (10,000 draws), the middle 90% of pass shares ran from #n.mc_lo to #n.mc_hi. This is a range over assumed scenarios, not a statistical confidence interval; across all 15 preset scenarios for an 80 cm robot, including a 1.5 m passing space, the pass share ranges from #n.sc_lo to #n.sc_hi. Around the 80 cm limit, each additional 10 cm of robot width removes about #n.elastic km of passing room at the baseline deduction. Fitting wait-class segments with 1.5 × 1.5 m passing bays at the 50 m spacing that Korean accessibility rules allow for access routes would take about #n.bays bays. Because the shortfall is local rather than citywide, we suggest that robot operating zones be set by effective width rather than total width, and that Seoul publish a robot-width zone map built from the same inventory.
]

// ───────────────────────── page 2: Korean abstract
#pagebreak()
#block(fill: surface, inset: 12pt, width: 100%, radius: 2pt)[
  #set text(font: ("Pretendard",), size: 9.5pt, lang: "ko")
  #set par(justify: true, leading: 0.85em)
  #text(11pt, weight: 700)[국문 초록 — 비켜 갈 자리: 서울 보도에서 배송로봇과 휠체어가 함께 지나갈 수 있는 구간은 얼마인가]
  #v(2pt)
  2023년부터 운행안전인증을 받은 실외이동로봇은 보행자로서 보도를 다닐 수 있다. 인증 대상 로봇의 폭은 800 mm 이하이고, 보도 폭이 2,500 mm 이상이면 1,200 mm까지 허용된다. 그런데 이 기준은 로봇 옆으로 휠체어가 지나갈 수 있는지를 묻지 않는다. 이 연구는 서울시 보도통계자료(특별시도 보도)에 실린 보도 구간 #(n.n)개(총연장 #n.total_km km)의 기록된 폭에 이 기준을 그대로 대어, 구간마다 ① 로봇과 휠체어가 나란히 지나갈 수 있는 '교행 가능', ② 마주치면 한쪽이 기다려야 하는 '대기 필요', ③ 적어도 한쪽(기준 시나리오에서는 휠체어)이 혼자서도 지나기 어려운 '진입 곤란'으로 나누었다. 로봇 폭 0.8 m, 휠체어 통행 폭 1.2 m(장애인등편의법 시행규칙의 접근로 유효폭), 가로수·기둥 등 시설물 공제 0.5 m를 기준으로 하면 교행 가능 구간은 보도 연장의 #n.pass, 대기 필요 #n.wait, 진입 곤란 #(n.narrow)였다. 나머지 #(n.short_km)km는 고르게 퍼져 있지 않다. 자치구별 교행 가능 비율은 #(n.gu_lo_s)에서 #(n.gu_hi_s)까지 벌어진다. 공제 폭을 0~1.0 m에서 고르게, 휠체어 기준을 0.915 m와 1.2 m 중 반반으로 뽑은 1만 회 모의에서 교행 가능 비율의 가운데 90%는 #(n.mc_lo)\~#(n.mc_hi)였다. 이는 관측 오차의 신뢰구간이 아니라 가정한 시나리오의 범위다. 현행 한도인 80 cm 부근에서 로봇 폭을 10 cm 줄이면 교행 가능 구간이 약 #(n.elastic) km 늘었다(공제 0.5 m 기준). 1.2 m 로봇이 허용되는 2.5 m 이상 보도에서도 연장의 #(n.rule_lt_wc)는 로봇 옆에 1.2 m가 남지 않았다. 장애인등편의법 시행규칙이 접근로에 둘 수 있게 한 1.5 m×1.5 m 교행구역을 대기 필요 구간에 50 m마다 둔다면 약 #(n.bays)곳이 된다. 로봇 운행구역을 총폭이 아닌 유효폭으로 정하고, 서울시가 같은 자료로 '로봇 폭별 운행구역 지도'를 공개할 것을 제안한다.

  #text(8.5pt, fill: sub)[*핵심어*: 실외이동로봇, 배송로봇, 휠체어 접근성, 보도 유효폭, 서울시 보도통계]
]
#v(4pt)
#text(8.5pt, fill: sub)[*Keywords*: outdoor mobile robots; sidewalk delivery robots; wheelchair accessibility; effective sidewalk width; Seoul; regulatory audit]

// ───────────────────────── I
= I. Certified robots became legal pedestrians in Korea in 2023, but the rule that lets them onto sidewalks does not consider whether a wheelchair user can still pass

Food and parcel robots now ride the sidewalks of Seoul's business districts. The legal basis came in two steps (Table 1). An amendment to the Road Traffic Act, in force from 19 October 2023, counts an outdoor mobile robot as a pedestrian once it holds an operating-safety certificate @rta2023. The amended Intelligent Robots Act, in force from 17 November 2023, created that certificate @ira2023 @motie2023. It covers robots of up to 500 kg and 15 km/h whose width does not exceed 800 mm; the width limit rises to 1,200 mm where the minimum width of the sidewalk on the robot's route is 2,500 mm or more @ira2023 @motie2023. Among the 16 certification tests is compliance with the robot's declared operating area @motie2023.

The width limit is a single number for the robot. It says nothing about the person who shares the sidewalk with it. A wheelchair user needs a clear path of about a metre or more. Korean accessibility rules require access routes to be at least 1.2 m wide and allow 1.5 × 1.5 m passing areas every 50 m so that two wheelchairs can pass @bfrule; the US standard sets a 36 in (0.915 m) minimum and a 60 in (1.525 m) passing space @ada2010. When a robot and a wheelchair meet on a sidewalk that cannot hold both, one of them has to back up or wait. In co-design sessions, people with mobility disabilities said that robots would leave them competing for sidewalk space @chi2024. In 2019 a wheelchair user in Pittsburgh reported being left in the road when a delivery robot occupied the only curb cut; the operator disputed parts of the account, and the university paused the service @ackerman2019 @wesa2019.

This paper asks one question: *on how much of Seoul's sidewalk network can a robot of the legal width pass a wheelchair user, and how does that change with the robot's width?* We answer it with the city's own inventory of sidewalk widths.

#figure(
  table(columns: (auto, 1fr), align: (left, left),
    [When], [What changed],
    [2022], [Seoul announces an 18-month delivery-robot demonstration at COEX and on Teheran-ro (June 2022 to November 2023) @seoulpilot.],
    [19 Oct 2023], [Road Traffic Act: certified outdoor mobile robots count as pedestrians @rta2023.],
    [16–17 Nov 2023], [Intelligent Robots Act amendment in force; certification limits set: ≤ 500 kg, ≤ 15 km/h, width ≤ 800 mm (≤ 1,200 mm where the sidewalk is ≥ 2,500 mm) @ira2023 @motie2023.],
    [2025–2026], [A food-delivery platform starts robot delivery in Yeoksam (February 2025) and extends it to Seongsu (May 2026) @yogiyo2025 @yogiyo2026.],
  ),
  caption: [*Table 1.* How robots arrived on Seoul's sidewalks.], kind: table)

// ───────────────────────── II
= II. Studies abroad rate how suitable sidewalks are for robots; we found none that tests a national robot-width limit against a citywide sidewalk-width inventory

Work on sidewalk robots and accessibility falls into three groups (Table 2); a recent review notes that large real-world deployments are still rarely evaluated @alverhed2024. The first group watches and asks people. Field video and observation of robots on campus and city sidewalks record how pedestrians and robots interact and when robots obstruct passage @gehrke2023 @weinberg2023, and in co-design work people with mobility disabilities said they expect to compete with robots for sidewalk space @chi2024. The second scores streets. The Robotability Score combines 19 open-data features of New York streets, with sidewalk width as one of them, into a suitability score for robots @robotability, and 101 sensor-robot runs in Stockholm measured how much of the sidewalk width is actually usable @kth2025. The third maps barriers for people: Project Sidewalk crowdsourced more than 200,000 accessibility labels across Washington, D.C. @projectsidewalk. Legal reviews describe how countries admit delivery robots but do not test the numbers against a street network @hoffmann2018.

Among the studies we reviewed (Table 2), we found none that takes a national robot-width limit, applies it to an official inventory of every sidewalk segment in a city, and reports how much length is left for a wheelchair beside the robot. That is the gap this paper fills. Because the method needs only a width column and a length column, any city with a sidewalk inventory can repeat it.

#figure(
  table(columns: (1.1fr, 1.3fr, 1fr, 1.4fr), align: left,
    [Study], [Question], [Data], [Difference from this paper],
    [Co-design with people with mobility disabilities @chi2024], [What do they need from public robots?], [Interviews, workshops], [Qualitative; no network-wide quantity],
    [Field observation @gehrke2023 @weinberg2023], [How do robots and pedestrians interact?], [Video, observation], [A few sites; no width rule],
    [Robotability Score @robotability], [Which streets suit robots?], [19 open-data features, New York], [Scores suitability for robots, not passing room for people; no legal width],
    [Robot field runs @kth2025], [How much width is usable?], [101 robot runs, Stockholm], [Measures selected streets, not a whole city],
    [Project Sidewalk @projectsidewalk], [Where are accessibility barriers?], [Crowdsourced labels], [Barriers for people; robots not considered],
    [Regulatory review @hoffmann2018], [How do laws admit delivery robots?], [Legal texts], [No test against street data],
    [*This paper*], [*How much of a city's sidewalk length lets a legal-width robot and a wheelchair pass?*], [*Official inventory, all segments*], [—],
  ),
  caption: [*Table 2.* Prior work and how this paper differs.], kind: table)

// ───────────────────────── III
= III. A three-way test sorts every recorded sidewalk segment into pass, wait, or too narrow

== Data
Seoul publishes an inventory of its sidewalks as open data under the Korea Open Government License Type 1 @seouldata. Its detailed sheet lists sidewalk segments on Seoul's city roads by route, side, location, length, width, area, paving block, permeability and construction year. We used the file #raw(n.file) (sheet “#n.sheet”). The columns we read are listed in Appendix B. The inventory is an administrative record, not a field survey; we treat width as recorded and return to this in Section VI. #n.area_check

#figure(
  table(columns: (1fr, auto, auto), align: (left, right, right),
    [Cleaning step], [Segments], [Length (km)],
    ..n.clean.flatten()),
  caption: [*Table 3.* Cleaning steps. Widths below 0.3 m or above 15 m are treated as entry errors.], kind: table)

== Test
Let $W$ be the recorded width of a segment, $d$ the width taken by trees, poles, signs and other furniture, $w_r$ the robot's width and $w_c$ the width a wheelchair user needs. The usable width is $W - d$, and each segment falls into one class:

$ "pass:" W - d >= w_r + w_c quad quad "wait:" max(w_r, w_c) <= W - d < w_r + w_c quad quad "too narrow:" W - d < max(w_r, w_c) $

Results are weighted by segment length, so they read as kilometres of sidewalk, not counts of rows. Figure 2 shows the test on a sidewalk cross-section and Table 4 lists the values we tried.

#figure(image(fig + "/fig2.svg", width: 92%),
  caption: [*Figure 2.* The pass test on a sidewalk cross-section (drawn to scale at the baseline values).]) <f2>

#figure(
  table(columns: (auto, auto, auto, 1fr), align: left,
    [Symbol], [Baseline], [Range tried], [Basis],
    [$w_r$ robot width], [0.8 m], [0.4–1.2 m, 0.1 m steps], [Certification limit 800 mm; 1,200 mm on sidewalks ≥ 2,500 mm @motie2023],
    [$w_c$ wheelchair path], [1.2 m], [0.915, 1.2, 1.5 m], [Korean access-route width 1.2 m and 1.5 m passing area @bfrule; US minimum clear width 36 in = 0.915 m and 60 in (1.525 m) passing space, rounded to 1.5 m here @ada2010],
    [$d$ furniture zone], [0.5 m], [0–1.0 m], [Assumption. Korean guidelines define effective width as total width minus the width of street furniture @sidewalkguide, and road rules set a 2.0 m minimum effective width @roadrule; the inventory records total width only],
  ),
  caption: [*Table 4.* Parameters. Only $d$ is an assumption; it is varied over its whole plausible range.], kind: table)

== Uncertainty and comparisons
Because $d$ is not recorded, we drew it 10,000 times from a uniform distribution on 0–1.0 m and drew $w_c$ as 0.915 or 1.2 m with equal chance, keeping $w_r = 0.8$ m, and report the median and the 5th–95th percentile range of the pass share. These distributions are our assumptions, not estimates from data, so the range describes the assumed scenarios and is not a confidence interval. The 1.5 m value is left out of the draw because Korean rules set it for two wheelchairs passing each other; its results are reported in Section IV. District and construction-period differences are shown with 95% bootstrap intervals (2,000 resamples of segments) @efron1993. These comparisons describe the inventory; they are not causal estimates. All code uses the Python standard library with a fixed random seed (20261227); it is published in the public repository given in Appendix B.

// ───────────────────────── IV
= IV. Results

== #n.lead#n.pass of Seoul's sidewalk length lets an 80 cm robot and a wheelchair pass each other
The median recorded width, weighted by length, is #n.median_w m (10th percentile #n.p10_w m, 90th #n.p90_w m). #n.ge.at("2.0") of the network is at least 2.0 m wide and #n.ge.at("2.5") is at least 2.5 m. Under the baseline, #n.pass_km km (#n.pass) is pass-class, #n.wait_km km (#n.wait) is wait-class and #n.narrow_km km (#n.narrow) is too narrow (Figure 3). At baseline this class means that the usable width is below the 1.2 m wheelchair path even when no robot is present; an 80 cm robot alone could still use part of it.

#figure(image(fig + "/fig3.svg", width: 100%),
  caption: [*Figure 3.* Distribution of recorded width, weighted by length. Colours show the class at baseline ($d$ = 0.5 m): segments of 2.5 m or more are pass-class, 1.7–2.5 m wait-class. #src]) <f3>

== Every 10 cm taken off a robot's width opens about #n.elastic km of passing room
Robot width is the one quantity that manufacturers and regulators control directly. Figure 4 shows pass-class length for each robot width. Around the 80 cm limit, each 10 cm adds about #n.elastic km at baseline (#n.elastic_range km across deductions from 0 to 1.0 m). With the deduction and wheelchair standard drawn as set out in Section III, the pass share has a median of #n.mc_med and its middle 90% runs from #n.mc_lo to #n.mc_hi. Across all 15 preset scenarios for an 80 cm robot it runs from #n.sc_lo (1.5 m passing space, 1.0 m deduction) to #n.sc_hi. The 0.5 m furniture-deduction baseline therefore sits inside the range of plausible answers, and no choice of $d$ changes the ordering of robot widths.

#figure(image(fig + "/fig4.svg", width: 100%),
  caption: [*Figure 4.* Pass-class length by robot width. Thin lines: furniture-zone deductions of 0, 0.25, 0.75 and 1.0 m; thick line: 0.5 m; shaded band: range between 0 and 1.0 m. $w_c$ = 1.2 m. #src]) <f4>

== The 2.5 m rule for 1.2 m robots leaves less than a wheelchair's width beside the robot on #n.rule_lt_wc of the sidewalks it opens
Sidewalks of 2.5 m or more make up #n.wide_km km (#n.wide_share of the network), and the rule lets 1.2 m robots onto all of them. Once 0.5 m of furniture is set aside, #n.rule_lt_wc of that length leaves less than 1.2 m beside such a robot and #n.rule_lt_ada leaves less than the US minimum of 0.915 m (Figure 5). Even with no deduction at all, the share below 1.2 m is #n.rule_lt_wc_d0. The rule checks total width against the robot alone; it does not reserve the width a wheelchair needs.

#figure(image(fig + "/fig5.svg", width: 100%),
  caption: [*Figure 5.* Width left beside a 1.2 m robot on sidewalks of 2.5 m or more ($d$ = 0.5 m). Orange: less than 0.915 m; grey: 0.915–1.2 m; blue: 1.2 m or more. #src]) <f5>

== #n.gu_title
The same robot faces very different networks depending on the district it is deployed in (Figure 6, Table 5). The gap between the highest and lowest district is #n.gu_gap percentage points. Segments managed by city-level bodies are kept separate: #n.other_managers.

#figure(image(fig + "/fig6.svg", width: 100%),
  caption: [*Figure 6.* Pass-class share of sidewalk length by district (baseline). Tiles are placed roughly by geography, not to scale. #src]) <f6>

#figure(
  table(columns: (1fr, auto, auto, auto, auto), align: (left, right, right, right, right),
    [District], [Length (km)], [Median width (m)], [Pass share], [95% interval],
    table.cell(colspan: 5, text(fill: sub)[Highest five]),
    ..n.gu_top.flatten(),
    table.cell(colspan: 5, text(fill: sub)[Lowest five]),
    ..n.gu_bottom.flatten()),
  caption: [*Table 5.* Districts with the highest and lowest pass share (districts with at least 30 segments; #n.gu_count in total). Intervals: bootstrap over segments.], kind: table)

== #n.year_title
Construction year is recorded for #n.year_cov of the cleaned segments. Figure 7 compares pass share and median width by period. The comparison is descriptive: older segments that were later widened may carry a newer year.

#figure(image(fig + "/fig7.svg", width: 100%),
  caption: [*Figure 7.* Pass share by construction period with 95% bootstrap intervals; labels give pass share and median width. #src]) <f7>

== #n.robust_title
Table 6 repeats the baseline under other choices. The pass share stays between #n.robust_lo and #n.robust_hi. Changes to weighting and outlier handling shift it by #(n.robust_data_txt)\; the assumed standards shift it by up to #n.robust_std_pp, which is why both are reported as ranges rather than single values.

#figure(
  table(columns: (1fr, auto), align: (left, right),
    [Check], [Pass share], ..n.robust.flatten()),
  caption: [*Table 6.* Robustness of the pass share (80 cm robot).], kind: table)

// ───────────────────────── V
= V. An effective-width rule, a robot-width zone map and passing bays would target the wait-class segments

Table 7 sets out three proposals that use data and rules that already exist.

#figure(
  table(columns: (0.9fr, 1fr, 1.6fr, 1fr), align: left,
    [Proposal], [Who], [What], [How to check it],
    [1. Effective-width rule], [Ministry of Trade, Industry and Energy; certification bodies], [Replace “sidewalk ≥ 2,500 mm” with “usable width ≥ robot width + 1.2 m” when certifying a robot's operating area.], [Share of each certified operating area that is pass-class],
    [2. Robot-width zone map], [Seoul road management and the 25 districts], [Publish, from the sidewalk inventory, which segments are pass, wait or too narrow for each robot width (0.1 m steps). Operators declare zones from the map.], [Map published; share of robot-km driven on pass-class segments],
    [3. Passing bays or yield-first rule on wait-class segments], [Districts; operators], [Add 1.5 × 1.5 m bays every 50 m (about #n.bays bays, #n.bay_area m² in total), or require robots to pull aside and stop for any wheelchair on these segments.], [Bays built; complaints about blocked passage],
  ),
  caption: [*Table 7.* Proposals. The bay count is a policy scenario, not a legal requirement: one bay per started 50 m within each wait-class segment, using the spacing that Korean rules allow on access routes @bfrule. The count therefore depends on how the inventory splits segments.], kind: table)

#figure(
  table(columns: (1fr, 1fr, 1.2fr), align: left,
    [What someone wants to know], [Today], [With this method],
    [An operator: where can our 70 cm robot go without blocking wheelchairs?], [Site visits, street by street], [Pass-class kilometres per district for 0.7 m, from one file],
    [A district: which of our sidewalks need passing bays first?], [No link between width records and robot rules], [List of wait-class segments sorted by length],
    [A wheelchair user group: how much of the city could robots block?], [Anecdotes], [#n.wait_km km wait-class and the robot width that removes it],
  ),
  caption: [*Table 8.* What the audit makes possible.], kind: table)

// ───────────────────────── VI
= VI. Limits: recorded width is not usable width, and segments have no coordinates

+ *Total versus usable width.* The inventory records total width. Trees, poles, bus stops, café tables and parked scooters reduce it by different amounts on each street. We bracket this with $d$ from 0 to 1.0 m, but a segment can have a narrow pinch point that an average width hides.
+ *Data quality and coverage.* The file is an administrative record. Rows with impossible values were removed (Table 3), but plausible wrong values remain. Widths are rounded: #n.half_m of length is recorded in 0.5 m steps, and #n.at_25 sits exactly at 2.5 m, the baseline pass threshold. This is why the 10 cm effect in Section IV jumps between #n.elastic_range km as the deduction changes. The detailed sheet covers sidewalks on designated city roads, which tend to be wider than local lanes, so the pass share for every footpath in Seoul is probably lower.
+ *No location.* Segments carry route names but no coordinates, so we cannot overlay robot delivery zones or pedestrian counts. A map would let the audit weight segments by how often robots and wheelchairs actually meet.
+ *Meeting frequency.* Wait-class length is a measure of exposure, not of conflicts. How often a robot and a wheelchair meet depends on traffic that the inventory does not record.

The next step is to measure usable width directly. Delivery robots carry sensors that detect the free space around them. If operators kept and shared such observations, with consent, the deduction $d$ could become a measurement instead of an assumption.

= Conclusion
The robot rules ask one question about sidewalk width: does the robot fit? This audit asks a second one: does a wheelchair still fit beside it? Across the #n.total_km km of city-road sidewalks in Seoul's inventory, an 80 cm robot leaves room to pass on #n.pass of sidewalk length. The #n.short_km km where it does not are concentrated in some districts (#n.gu_lo_short of length in #n.gu_lo), so a segment-level zone map is a better tool than one citywide width threshold. Near the 80 cm limit, each 10 cm of robot width is worth about #n.elastic km of passing room, and #n.rule_lt_wc of the length opened to 1.2 m robots leaves less than 1.2 m beside them. All three numbers can be recalculated from the public inventory with the published code (Appendix B) for any robot width from 0.4 to 1.2 m.

#[
  #set text(8.5pt)
  #set par(leading: 0.55em)
  #bibliography("refs.yml", title: "References", style: "ieee")
]

// ───────────────────────── appendices
#pagebreak()
= Appendix A. Scenario grid
#figure(
  table(columns: 5, align: right,
    [Robot $w_r$ (m)], [Deduction $d$ (m)], [Pass], [Wait], [Too narrow],
    ..n.grid.flatten()),
  caption: [*Table A1.* Share of sidewalk length by class, $w_c$ = 1.2 m. The full grid (9 robot widths × 3 wheelchair widths × 5 deductions) is in `results.json` in the code repository (Appendix B).], kind: table)

#figure(
  table(columns: 3, align: right,
    [Robot $w_r$ (m)], [Deduction $d$ (m)], [Pass (w_c 0.915 m)], ..n.grid_ada.flatten()),
  caption: [*Table A2.* Pass share under the looser US wheelchair width.], kind: table)

= Appendix B. Reproducing the results
The code (`load_xlsx.py`, `model.py`, `figs.py`, `numbers.py`), the full results grid (`results.json`) and the numbers quoted in the text (`n.json`) are published at #link("https://github.com/sesepark/contest-room-to-pass")[github.com/sesepark/contest-room-to-pass]. The steps are:
+ Download the Seoul sidewalk statistics file @seouldata (file used: #raw(n.file), sheet “#n.sheet”; columns read: #n.columns).
+ `python3 load_xlsx.py <file.xlsx> segments.json` — reads the sheet with width and length columns (standard library only).
+ `python3 model.py segments.json results.json` — cleaning (Table 3), classes, grid, Monte Carlo (10,000 draws) and bootstrap (2,000 resamples), seed 20261227.
+ `python3 figs.py results.json fig/` and `python3 numbers.py results.json n.json` — figures and the numbers quoted in the text.
+ `typst compile main.typ` — this document.

= Appendix C. Data and AI use statement
#table(columns: (auto, 1fr), align: left,
  [Tool], [What it did],
  [Claude Opus 5.5 (Anthropic)], [Chose the research question from the participant's stated interests, searched laws and literature, wrote the analysis and figure code, and drafted the text.],
  [GPT-based Codex agent (OpenAI)], [Checked that each cited source exists and that the cited facts match the source; its corrections (for example, that the 50 m passing area is optional) were applied.],
  [GitHub Copilot], [Reviewed the English wording of the title, abstract and headings; Claude applied the suggestions it judged correct.],
  [Python 3 standard library, Typst], [All numbers and figures are computed from the public data by code; no figure is AI-generated.],
)
#text(8.5pt, fill: sub)[No human edited the wording before submission. All figures are drawn by code from the data; no image was generated by an image model.]
