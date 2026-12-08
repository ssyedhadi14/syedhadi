/* IELTS General Training free portal: content.
   All passages, scripts, questions and model answers are original material written for syedcreates.com/ielts.
   Answers: arrays list every accepted form (matching is case and punctuation insensitive). */
window.IELTS_DATA = {
  /* ---------------- LISTENING (Mock Test 1) ---------------- */
  listening: {
    title: "Listening, Mock Test 1",
    minutes: 30,
    parts: [
      {
        name: "Part 1",
        context: "A phone call to a leisure centre about a swimming course.",
        voices: { R: "f1", M: "f2" },
        script: [
          ["R", "Good morning, Riverside Leisure Centre. How can I help you?"],
          ["M", "Hi. I'd like to sign up for the adult swimming course, the beginners' one."],
          ["R", "That's Level 1. Lovely. I'll just take a few details. Can I have your name, please?"],
          ["M", "Maya Fernsby."],
          ["R", "Could you spell the surname for me?"],
          ["M", "Yes, it's F, E, R, N, S, B, Y."],
          ["R", "Thank you. And your address?"],
          ["M", "Forty-two Holloway Road. That's H, O, L, L, O, W, A, Y."],
          ["R", "And the postcode?"],
          ["M", "B, N, 7, 4, Q, T."],
          ["R", "B N 7, 4 Q T. Great. And what's the best number to contact you on?"],
          ["M", "My mobile. It's 0 7 7 1 2, 4 4 8, 3 0 9."],
          ["R", "0 7 7 1 2, 4 4 8, 3 0 9. Thanks. Now, we run Level 1 on Tuesday and Wednesday evenings."],
          ["M", "Tuesday would be best. Oh, actually, no. I'm on a training course at work on Tuesdays until March. Wednesday, please."],
          ["R", "Wednesday it is. The Tuesday class starts at half past six, and the Wednesday one starts at quarter past seven."],
          ["M", "Quarter past seven is fine."],
          ["R", "The course runs for eight weeks. There's a longer ten-week course in the summer, but this one is eight weeks."],
          ["M", "And how much does it cost?"],
          ["R", "The full price is one hundred and twenty pounds. But if you live in the borough, you get twenty percent off, which brings it down to ninety-six pounds."],
          ["M", "I do live locally, so that's great."],
          ["R", "You'll need to bring a swimming cap, which is compulsory, and some goggles. Towels can be hired here, so don't worry about bringing one of those."],
          ["M", "OK, no problem."],
          ["R", "And just for our records, what made you decide to join? Did you see it on our website?"],
          ["M", "I did see a leaflet in the library, but really it was a colleague who persuaded me. She did the course last year."],
          ["R", "Lovely, I'll put that down. Recommended by a colleague. You're all booked in."]
        ],
        groups: [
          {
            type: "gap",
            instr: "Complete the form below. Write ONE WORD AND/OR A NUMBER for each answer.",
            html: `<div class="ix-form"><h4>Riverside Leisure Centre: course enrolment</h4>
<p>Course: Adult swimming, Level 1 <i>(example)</i></p>
<p>Surname: {{1}}</p>
<p>Address: 42 {{2}} Road</p>
<p>Postcode: {{3}}</p>
<p>Mobile number: {{4}}</p>
<p>Class day: {{5}} evening</p>
<p>Start time: {{6}} pm</p>
<p>Length of course: {{7}} weeks</p>
<p>Fee after discount: £{{8}}</p>
<p>Must bring: swimming cap and {{9}}</p>
<p>Joined because: recommended by a {{10}}</p></div>`,
            answers: {
              1: ["fernsby"], 2: ["holloway"], 3: ["bn74qt"], 4: ["07712448309"], 5: ["wednesday"],
              6: ["7.15", "7:15", "715", "quarter past seven"], 7: ["8", "eight"], 8: ["96", "ninety six", "ninetysix"],
              9: ["goggles"], 10: ["colleague"]
            }
          }
        ]
      },
      {
        name: "Part 2",
        context: "A volunteer coordinator talks to visitors at a community garden.",
        voices: { D: "m1" },
        script: [
          ["D", "Hello everyone, and thanks for coming to this open morning at Westbrook Community Garden. I'm Dan Okafor, and I coordinate our volunteers. Let me tell you a little about the garden first."],
          ["D", "A lot of people assume this site used to be a car park, and it's true that for a few years part of it was used for parking. But the land was originally a railway yard, where goods trains were loaded, and you can still see some of the old rails near the main gate."],
          ["D", "Now, our volunteers. When we started, we expected most of our helpers to be retired people with time on their hands. We do have some, as well as a few students during the holidays. But in fact, more than half of our volunteers are office workers, who come along at weekends to get away from their screens."],
          ["D", "If you'd like to join us, you don't need to register online, and you don't need to bring any equipment. We provide gloves and tools free of charge. The only thing every new volunteer must do is attend a short safety talk on their first visit. It takes about twenty minutes."],
          ["D", "So what happens to everything we grow? For a while we sold vegetables at the Saturday market, and there's been some talk of opening a café. But these days, almost all of our produce goes to the local food bank, which passes it on to families in the area."],
          ["D", "As for what's coming up, we'd hoped to put beehives in this spring, but that's been delayed until next year. The children's play area opened last summer and has been very popular. And next month, we're launching a series of composting workshops, which are open to everyone."],
          ["D", "Right. Let me go through the weekly timetable, because different activities happen on different days. Please note that the garden is closed to volunteers on Tuesdays. Tool repair sessions, where we fix and sharpen the equipment, take place on Mondays. Pond cleaning used to be on Wednesdays, but we've moved it to Fridays so that more people can help. Seed planting happens on Wednesdays during the growing season. Guided tours for visitors run every Sunday afternoon. And finally, our cooking demonstrations, where we show people what to do with seasonal vegetables, are on Saturdays, right next to the market."]
        ],
        groups: [
          {
            type: "mcq",
            instr: "Choose the correct letter, A, B or C.",
            items: [
              { n: 11, q: "The garden site was originally", opts: ["a car park.", "a railway yard.", "a school playing field."], ans: "B" },
              { n: 12, q: "Most of the garden's volunteers are", opts: ["retired people.", "students.", "office workers."], ans: "C" },
              { n: 13, q: "On their first visit, new volunteers must", opts: ["attend a safety talk.", "buy their own gloves.", "register online."], ans: "A" },
              { n: 14, q: "Most of the garden's produce is", opts: ["sold at a market.", "given to a food bank.", "used in a café."], ans: "B" },
              { n: 15, q: "Next month the garden will start", opts: ["keeping bees.", "a children's play area.", "composting workshops."], ans: "C" }
            ]
          },
          {
            type: "match",
            instr: "Which day is each activity held? Choose FIVE answers from the list, A to F.",
            options: { A: "Monday", B: "Tuesday", C: "Wednesday", D: "Friday", E: "Saturday", F: "Sunday" },
            items: [
              { n: 16, q: "Tool repair", ans: "A" },
              { n: 17, q: "Pond cleaning", ans: "D" },
              { n: 18, q: "Seed planting", ans: "C" },
              { n: 19, q: "Guided tours", ans: "F" },
              { n: 20, q: "Cooking demonstrations", ans: "E" }
            ]
          }
        ]
      },
      {
        name: "Part 3",
        context: "Two colleagues, Tom and Priya, plan a presentation for their manager.",
        voices: { P: "f2", T: "m1" },
        script: [
          ["P", "Tom, have you got a minute to go over the energy presentation for Ms Hale on Friday?"],
          ["T", "Sure. Where do you want to start?"],
          ["P", "Well, the main message is that the office could cut its energy bill quite a lot. When we did the survey, what surprised you most?"],
          ["T", "Honestly, I thought lighting would be the biggest problem. But it was computers. Nearly half the staff leave their machines switched on overnight."],
          ["P", "That surprised me too. I assumed heating would be top of the list."],
          ["P", "So how should we open? I was thinking of starting with the figures."],
          ["T", "Figures can be a bit dry right at the start. What about the photo we took of the empty office at midnight, with all the screens glowing? It makes the point straight away."],
          ["P", "Good idea. We'll show the photo, then the figures."],
          ["T", "What about the recommendations? I think we should suggest automatic timers on the printers."],
          ["P", "The printers don't actually use much, though. I think the strongest recommendation is motion sensors for the meeting room lights, because those rooms are empty most of the day."],
          ["T", "Fair enough, and it's simpler too. Let's put that first."],
          ["P", "Should we mention the cost of the sensors?"],
          ["T", "Definitely. Ms Hale will ask. The supplier quoted eighteen hundred pounds, but the money would come back within a year through lower bills."],
          ["P", "And who should be responsible for checking that things are switched off at night?"],
          ["T", "I don't think it should be the managers. They're too busy. And it's not fair to ask the cleaners. Why not have a volunteer from each team? An energy champion."],
          ["P", "I like that. Now, timing. Ms Hale said we have fifteen minutes."],
          ["T", "Let's aim for twelve, then, and leave time for questions."],
          ["P", "We should give people something to take away. I'll put together a one-page summary."],
          ["T", "And I was going to book the projector, but the room has a big screen now, so I'll just bring my laptop."],
          ["P", "We should also mention the response rate. Seventy-two percent of staff answered the survey, which is really high."],
          ["T", "Good point. And finally, a review date. I'd say in six months. Actually, no. Ms Hale prefers quarterly updates, so let's say three months."],
          ["P", "Three months it is."]
        ],
        groups: [
          {
            type: "mcq",
            instr: "Choose the correct letter, A, B or C.",
            items: [
              { n: 21, q: "What surprised Tom most about the survey results?", opts: ["the amount of lighting used", "computers left on overnight", "the cost of heating"], ans: "B" },
              { n: 22, q: "How will they begin the presentation?", opts: ["with a set of figures", "with a photograph", "with a question for the audience"], ans: "B" },
              { n: 23, q: "Which recommendation will they present first?", opts: ["timers on printers", "motion sensors for lights", "replacing old computers"], ans: "B" },
              { n: 24, q: "According to Tom, the sensors would", opts: ["pay for themselves within a year.", "be installed free of charge.", "need replacing every year."], ans: "A" },
              { n: 25, q: "Who do they suggest should check that equipment is switched off?", opts: ["managers", "cleaning staff", "a volunteer from each team"], ans: "C" }
            ]
          },
          {
            type: "gap",
            instr: "Complete the sentences below. Write NO MORE THAN TWO WORDS AND/OR A NUMBER for each answer.",
            html: `<ol class="ix-sent" start="26">
<li>The presentation should last about {{26}} minutes.</li>
<li>Priya will prepare a one-page {{27}}.</li>
<li>Tom will bring his {{28}}.</li>
<li>{{29}} percent of staff answered the survey.</li>
<li>They will suggest reviewing progress after {{30}} months.</li></ol>`,
            answers: { 26: ["12", "twelve"], 27: ["summary"], 28: ["laptop"], 29: ["72", "seventy two", "seventytwo"], 30: ["3", "three"] }
          }
        ]
      },
      {
        name: "Part 4",
        context: "A lecture on the history of the bicycle in cities.",
        voices: { L: "f1" },
        script: [
          ["L", "Today I'm going to talk about how the bicycle has shaped city life, from its invention to the present day."],
          ["L", "The earliest version, built in Germany in 1817, had no pedals at all. Riders pushed it along with their feet, and it was mainly seen as a toy for wealthy young men."],
          ["L", "In the 1870s came the high-wheeler, with an enormous front wheel. It was fast, but it was also extremely dangerous, because riders often fell forwards over the handlebars."],
          ["L", "The real breakthrough was the so-called safety bicycle of the 1880s, which had two wheels of the same size and a chain that drove the back wheel. Soon afterwards, air-filled tyres made riding far more comfortable, and comfort was what turned cycling into a mass activity."],
          ["L", "The bicycle had important social effects. For many women, it offered a new kind of independence, because they could travel without a companion. It even changed fashion, as heavy skirts were replaced by more practical clothing."],
          ["L", "In the twentieth century, however, cycling declined in most cities as cars became affordable for ordinary families. Planners built wide roads for traffic, and cyclists were pushed to the edges."],
          ["L", "From the 1970s, partly because of fuel shortages, some cities began to reverse this trend. Copenhagen and Amsterdam invested heavily in separated cycle lanes, and today more people in Copenhagen commute by bike than by car."],
          ["L", "More recently, bike-sharing schemes have spread to hundreds of cities. The first schemes failed because of theft, as bikes simply disappeared, but modern systems use smartphone apps and GPS tracking."],
          ["L", "Finally, research suggests that the biggest barrier to cycling today is not distance or weather, but concerns about safety. That is why protected lanes remain the most important investment a city can make."]
        ],
        groups: [
          {
            type: "gap",
            instr: "Complete the notes below. Write ONE WORD ONLY for each answer.",
            html: `<div class="ix-form"><h4>The bicycle in cities</h4>
<p><b>Early designs</b></p>
<p>1817 machine: no {{31}}, pushed with the feet</p>
<p>1870s high-wheeler: fast but {{32}}</p>
<p>1880s safety bicycle: equal wheels, a {{33}} drove the back wheel</p>
<p>Air-filled tyres improved {{34}}</p>
<p><b>Social effects</b></p>
<p>Gave women more {{35}}</p>
<p>Changed {{36}}, for example skirts</p>
<p><b>Decline and return</b></p>
<p>Decline as cars became {{37}}</p>
<p>1970s: fuel {{38}} encouraged a revival</p>
<p>Early bike-sharing failed because of {{39}}</p>
<p>Biggest barrier today: concerns about {{40}}</p></div>`,
            answers: {
              31: ["pedals"], 32: ["dangerous"], 33: ["chain"], 34: ["comfort"], 35: ["independence"],
              36: ["fashion", "clothing"], 37: ["affordable"], 38: ["shortages", "shortage"], 39: ["theft"], 40: ["safety"]
            }
          }
        ]
      }
    ]
  },

  /* ---------------- READING (General Training, Mock Test 1) ---------------- */
  reading: {
    title: "Reading (General Training), Mock Test 1",
    minutes: 60,
    sections: [
      {
        name: "Section 1",
        texts: [
          {
            title: "Evening classes at Northfield Adult College",
            html: `<p><b>A. Pottery for Pleasure</b><br>Tuesdays, 6.30 to 8.30 pm. Make bowls, cups and tiles in our fully equipped studio. Clay and glazes are included. Join in any week you like and pay per session: £12, or £8 if you are over 60.</p>
<p><b>B. Conversational Spanish</b><br>Thursdays, 7 to 9 pm, for ten weeks. Build confidence in everyday conversation with a native speaker. The course finishes with a group dinner at a local Spanish restaurant, which is included in the fee. Please note that no certificate is awarded.</p>
<p><b>C. Digital Photography</b><br>Saturday mornings, 10 am to 12 noon, for six weeks. Learn to control light, focus and composition. Students must bring their own digital camera. Mobile phones are not suitable for this course.</p>
<p><b>D. Bookkeeping for Small Businesses</b><br>Mondays, 6 to 8 pm, for eight weeks. Ideal for sole traders and anyone running a small firm. Covers invoices, expenses and preparing a simple tax return. Laptops are provided.</p>
<p><b>E. Emergency First Aid</b><br>Wednesdays, 6.30 to 9 pm, for four weeks. Learn how to respond to common emergencies at home and at work. Participants who pass the final assessment receive a certificate valid for three years.</p>`
          },
          {
            title: "Harbour Ferries: winter timetable",
            html: `<p><b>Valid from 1 November to 31 March</b></p>
<p>From 1 November, ferries between Port Lindell and Cray Island will run every 90 minutes instead of every hour. The first departure from Port Lindell will be at 7.00 and the last at 19.00. On Sundays, there will be no service before 10.00.</p>
<p>Vehicle bookings must now be made at least 24 hours in advance, either online or at the ticket office. Foot passengers do not need to book.</p>
<p>Return tickets are valid for one month. Season tickets bought before 1 November will continue to be accepted until they expire.</p>
<p>The on-board café will be closed throughout the winter period, but hot drinks are available from vending machines on the main deck.</p>
<p>In stormy weather, sailings may be cancelled at short notice. Please check our website or listen to Radio Lindell for updates. Passengers whose sailing is cancelled may travel on the next available ferry at no extra charge.</p>
<p>Dogs are welcome on the outside deck only.</p>`
          }
        ],
        groups: [
          {
            type: "match",
            instr: "Questions 1 to 7. Look at the five evening classes, A to E. Which class is described in each statement? You may use any letter more than once.",
            options: { A: "Pottery for Pleasure", B: "Conversational Spanish", C: "Digital Photography", D: "Bookkeeping for Small Businesses", E: "Emergency First Aid" },
            items: [
              { n: 1, q: "offers a qualification to successful students", ans: "E" },
              { n: 2, q: "requires students to supply their own equipment", ans: "C" },
              { n: 3, q: "is designed for people who run their own business", ans: "D" },
              { n: 4, q: "includes a meal", ans: "B" },
              { n: 5, q: "has a lower price for older students", ans: "A" },
              { n: 6, q: "takes place at the weekend", ans: "C" },
              { n: 7, q: "allows students to start at any time", ans: "A" }
            ]
          },
          {
            type: "tfng",
            instr: "Questions 8 to 14. Read the ferry notice. Choose TRUE if the statement agrees with the information, FALSE if it contradicts the information, or NOT GIVEN if there is no information on this.",
            items: [
              { n: 8, q: "During the winter there will be fewer sailings than at other times of year.", ans: "TRUE" },
              { n: 9, q: "The last ferry from Port Lindell leaves at 7 pm.", ans: "TRUE" },
              { n: 10, q: "On Sundays the first ferry leaves at 9.00.", ans: "FALSE" },
              { n: 11, q: "Foot passengers must book at least a day in advance.", ans: "FALSE" },
              { n: 12, q: "Ticket prices will rise on 1 November.", ans: "NOT GIVEN" },
              { n: 13, q: "Hot food will be served on board during the winter.", ans: "FALSE" },
              { n: 14, q: "Passengers whose sailing is cancelled can claim a full refund.", ans: "NOT GIVEN" }
            ]
          }
        ]
      },
      {
        name: "Section 2",
        texts: [
          {
            title: "Calloway Logistics: your first week",
            html: `<p>Welcome to Calloway Logistics. This guide explains what to expect during your first week with us.</p>
<p><b>Arriving.</b> On your first day, please report to the main reception at 8.30, not to your department. You will be given a temporary pass. Your permanent ID card, which includes your photograph, will be ready by Wednesday.</p>
<p><b>Induction.</b> Monday morning is spent with the Human Resources team, who will go through your contract and explain how to request holidays using the online staff portal. In the afternoon you will meet your line manager.</p>
<p><b>Safety.</b> Because our warehouse contains heavy machinery, all new staff, including office workers, must complete a fire and safety course before going onto the warehouse floor. This course takes place on Tuesday. High-visibility jackets must be worn at all times in the warehouse and are provided free. Safety boots are also supplied, but you must give your shoe size to HR before you start.</p>
<p><b>Buddy scheme.</b> Every new employee is paired with an experienced colleague, known as a buddy, who can answer everyday questions, such as where to find stationery or how to book a meeting room.</p>
<p><b>Meals.</b> The staff canteen is open from 7 am to 3 pm. Meals are subsidised, and you can pay using your ID card.</p>
<p><b>Parking.</b> Parking spaces are limited and are allocated according to distance from home. Staff who live within two miles are encouraged to cycle, and secure bike storage is available behind the loading bay.</p>
<p><b>End of the week.</b> On Friday afternoon you will have a short review meeting with your manager to discuss how the week has gone and to set goals for your probation period, which lasts six months.</p>`
          },
          {
            title: "Requesting flexible working",
            html: `<p>Calloway supports flexible working where it fits the needs of the business. Flexible working can include part-time hours, compressed hours (working full-time hours over four days), job sharing, and working from home for part of the week.</p>
<p><b>Who can apply.</b> Any employee who has completed their probation period may apply. One request can be made in any twelve-month period.</p>
<p><b>How to apply.</b> Complete the flexible working form, available in the HR section of the staff portal, and send it to your line manager. Explain the change you want, the date you would like it to start, and how you think it might affect your team.</p>
<p><b>What happens next.</b> Your manager will arrange a meeting with you within 28 days of receiving your form. You may bring a colleague to this meeting if you wish. A decision will normally be given in writing within two weeks of the meeting.</p>
<p><b>If your request is turned down.</b> You can appeal within 14 days. Appeals are heard by a senior manager from a different department.</p>
<p><b>Trial periods.</b> Where a manager is unsure whether a new arrangement will work, they may agree a trial period, usually of three months, before the change becomes permanent.</p>`
          }
        ],
        groups: [
          {
            type: "gap",
            instr: "Questions 15 to 21. Complete the sentences below. Write NO MORE THAN TWO WORDS from the text for each answer.",
            html: `<ol class="ix-sent" start="15">
<li>On their first day, new staff should go to the {{15}}.</li>
<li>Until their ID card is ready, new employees use a {{16}}.</li>
<li>Holidays are requested through the online {{17}}.</li>
<li>All staff must complete a course before going onto the {{18}}.</li>
<li>New staff need to tell HR their {{19}} before they start.</li>
<li>Everyday questions can be answered by your {{20}}.</li>
<li>Bike storage is located behind the {{21}}.</li></ol>`,
            answers: {
              15: ["main reception", "reception"], 16: ["temporary pass"], 17: ["staff portal"], 18: ["warehouse floor"],
              19: ["shoe size"], 20: ["buddy"], 21: ["loading bay"]
            }
          },
          {
            type: "gap",
            instr: "Questions 22 to 27. Answer the questions below. Write NO MORE THAN THREE WORDS AND/OR A NUMBER from the text for each answer.",
            html: `<ol class="ix-sent" start="22">
<li>What must employees complete before they can apply? {{22}}</li>
<li>How many requests can an employee make in a twelve-month period? {{23}}</li>
<li>Who should the completed form be sent to? {{24}}</li>
<li>Who may come with the employee to the meeting? {{25}}</li>
<li>Who hears an appeal? {{26}}</li>
<li>How long does a trial period usually last? {{27}}</li></ol>`,
            answers: {
              22: ["probation period", "their probation period", "probation", "the probation period"], 23: ["one", "1"],
              24: ["line manager", "their line manager", "your line manager"], 25: ["a colleague", "colleague"],
              26: ["a senior manager", "senior manager"], 27: ["three months", "3 months"]
            }
          }
        ]
      },
      {
        name: "Section 3",
        texts: [
          {
            title: "The return of the night train",
            html: `<p><b>A</b> In the first half of the twentieth century, travelling overnight by train was associated with glamour. Sleeping cars, introduced on long-distance European routes in the 1870s, offered polished wood panelling, starched linen and dining carriages where passengers dressed for dinner. For the wealthy, the journey itself was part of the holiday, and famous services between capital cities became the setting for novels and films.</p>
<p><b>B</b> From the 1960s onwards, however, night trains began to disappear. Cheaper air travel shortened journeys that had once taken a whole night, and new high-speed rail lines allowed travellers to cover long distances in daylight. Many night services were poorly maintained and increasingly unreliable, which drove passengers away still further. By the early 2010s, several national rail companies had withdrawn their sleeper services entirely, and many observers assumed that the night train would soon be no more than a historical curiosity.</p>
<p><b>C</b> Yet in the last decade, interest has revived. Part of the reason is environmental: a passenger travelling by rail typically produces a fraction of the carbon emissions of the same trip by air, and many travellers now feel uncomfortable about flying short distances. There is also a practical argument. A traveller who boards a train in the evening and arrives in a city centre the next morning saves the cost of a hotel night, and avoids the long journeys to and from airports, as well as the time spent queueing at security.</p>
<p><b>D</b> Public authorities have responded. In 2016, when Germany's national operator announced that it would stop running sleeper trains, the Austrian railway company took over many of the routes and ordered new carriages. Its decision proved popular, and passenger numbers grew steadily. Several European governments have since offered funding to restart routes, and the European Union has identified night trains as one way of reducing emissions from transport.</p>
<p><b>E</b> Running a night train profitably, however, remains difficult. A sleeper carriage carries far fewer passengers than an ordinary seated carriage, because beds take up much more space, yet the train still needs staff throughout the night. Carriages are also used only once in every twenty-four hours, whereas a daytime train can make several journeys in the same period. As a result, ticket prices are often higher than travellers expect, and many routes depend on public money to survive.</p>
<p><b>F</b> International routes face additional problems. Railway systems were developed separately in each country, so signalling equipment, electrical power supplies and even safety rules may differ on either side of a border. A train may need to change locomotives, or carry equipment for several systems, and its crew must be qualified to work in every country it passes through. Booking can also be complicated, as there is often no single website that sells tickets for the whole journey.</p>
<p><b>G</b> Despite these obstacles, supporters are optimistic. New carriages with private compartments, each with its own shower, are designed to attract travellers who might otherwise fly. Some operators are experimenting with simple capsule-style beds at lower prices for younger passengers. If governments continue to invest and borders become easier to cross, the night train may become an ordinary choice rather than a nostalgic luxury.</p>`
          }
        ],
        groups: [
          {
            type: "match",
            instr: "Questions 28 to 34. The text has seven paragraphs, A to G. Choose the correct heading for each paragraph from the list of headings below.",
            options: {
              i: "A decline that seemed final", ii: "Comfort that rivals a hotel room", iii: "Why travellers are looking again",
              iv: "Governments step in", v: "A problem of profit", vi: "The challenge of crossing borders",
              vii: "Early glamour and luxury", viii: "Planes become faster", ix: "What the future may hold"
            },
            items: [
              { n: 28, q: "Paragraph A", ans: "vii" }, { n: 29, q: "Paragraph B", ans: "i" }, { n: 30, q: "Paragraph C", ans: "iii" },
              { n: 31, q: "Paragraph D", ans: "iv" }, { n: 32, q: "Paragraph E", ans: "v" }, { n: 33, q: "Paragraph F", ans: "vi" },
              { n: 34, q: "Paragraph G", ans: "ix" }
            ]
          },
          {
            type: "mcq",
            instr: "Questions 35 to 37. Choose the correct letter, A, B or C.",
            items: [
              { n: 35, q: "According to paragraph B, one reason passengers stopped using night trains was that", opts: ["tickets became too expensive.", "services were often unreliable.", "buses were faster on long routes."], ans: "B" },
              { n: 36, q: "In paragraph C, the writer says a practical benefit of night trains is that travellers", opts: ["can work during the journey.", "do not need to pay for a hotel.", "can take more luggage."], ans: "B" },
              { n: 37, q: "What happened in 2016?", opts: ["Austria stopped running sleeper trains.", "The European Union paid for new routes.", "An Austrian company took over German routes."], ans: "C" }
            ]
          },
          {
            type: "gapbox",
            instr: "Questions 38 to 40. Complete the summary using the list of words, A to H, below. Write the correct letter.",
            box: { A: "space", B: "staff", C: "once", D: "twice", E: "systems", F: "passengers", G: "prices", H: "stations" },
            html: `<p class="ix-summary">Night trains are hard to run at a profit. Because beds need a lot of {{38}}, each carriage carries fewer people. Carriages are also used only {{39}} a day. International services are complicated because each country has its own {{40}} for signalling, power and safety.</p>`,
            answers: { 38: ["A"], 39: ["C"], 40: ["E"] }
          }
        ]
      }
    ]
  },

  /* ---------------- WRITING (General Training) ---------------- */
  writing: {
    task1: [
      { id: "w1a", tone: "Formal", prompt: "You recently bought a washing machine from an electrical store. It was delivered three days late, and when it arrived it was damaged.", bullets: ["describe the problem", "explain how this has affected you", "say what you would like the store to do"], open: "Dear Sir or Madam,", close: "Yours faithfully," },
      { id: "w1b", tone: "Semi-formal", prompt: "Your neighbour recently got a dog, and it barks for long periods while they are at work.", bullets: ["describe the situation", "explain how it is affecting you", "suggest a solution"], open: "Dear Mr / Mrs [surname],", close: "Kind regards," },
      { id: "w1c", tone: "Informal", prompt: "A friend from another country is coming to stay in your city for a week.", bullets: ["suggest places they should visit", "recommend the best way to travel around", "invite them to dinner with your family"], open: "Dear [first name],", close: "Best wishes," },
      { id: "w1d", tone: "Formal", prompt: "You would like to change your working hours.", bullets: ["explain why you want to change your hours", "say what hours you would like to work", "explain how your work will still be covered"], open: "Dear Ms / Mr [surname],", close: "Yours sincerely," },
      { id: "w1e", tone: "Informal", prompt: "A friend looked after your home and plants while you were away on holiday.", bullets: ["thank your friend", "tell them about your holiday", "suggest a way you could repay the favour"], open: "Dear [first name],", close: "Love, / Cheers," },
      { id: "w1f", tone: "Formal", prompt: "Several street lights on the road where you live have not worked for over a month.", bullets: ["describe the problem", "explain why it is dangerous", "say what action you would like the council to take"], open: "Dear Sir or Madam,", close: "Yours faithfully," }
    ],
    task2: [
      { id: "w2a", type: "Discuss both views", prompt: "Some people think employers should let staff work from home whenever they want. Others believe employees should be in the workplace every day. Discuss both views and give your own opinion." },
      { id: "w2b", type: "Causes and effects", prompt: "In many countries, people are moving from the countryside to cities. Why is this happening? Is it a positive or a negative development?" },
      { id: "w2c", type: "Problems and solutions", prompt: "Children today spend a large part of their free time looking at screens. What problems does this cause, and what can be done about it?" },
      { id: "w2d", type: "Agree or disagree", prompt: "Some people believe that renting a home is a better choice than buying one. To what extent do you agree or disagree?" },
      { id: "w2e", type: "Agree or disagree", prompt: "Public transport in cities should be free for everyone. To what extent do you agree or disagree?" },
      { id: "w2f", type: "Advantages and disadvantages", prompt: "More adults are learning a foreign language than in the past. Why is this? Do the advantages of learning a language as an adult outweigh the disadvantages?" }
    ],
    models: {
      w1a: `Dear Sir or Madam,

I am writing to complain about a washing machine I bought from your Bridge Street branch on 3 March (order number 55821).

I was promised delivery on Saturday 8 March, so I arranged to stay at home all day. However, nobody arrived, and the machine was not delivered until the following Tuesday. To make matters worse, when the drivers unpacked it, I noticed that the door was cracked and the front panel was badly dented.

This has caused me considerable inconvenience. I had to take an unpaid day off work for the second delivery, and for over a week I have had to use a launderette, which has cost me both time and money.

I would therefore like you to replace the machine with an undamaged one as soon as possible and to collect the faulty one at a time that suits me. I would also appreciate some compensation for the launderette costs and my lost day's pay.

I look forward to hearing from you.

Yours faithfully,
Anita Rao`,
      w2a: `Since the pandemic, many companies have allowed staff to work remotely, and the question of whether employees should be free to choose where they work has become a common debate. While there are good reasons to want people in the office, I believe a flexible approach is usually best.

On the one hand, there are strong arguments for daily attendance. Working side by side makes it easier to share ideas quickly and to solve problems without waiting for a reply to an email. New employees in particular learn a great deal by watching experienced colleagues, which is difficult to replicate on a video call. Managers may also find it easier to support their teams and to notice when someone is struggling.

On the other hand, allowing staff to work from home brings clear benefits. Employees save the time and money they would otherwise spend commuting, and many find they can concentrate better away from a noisy open-plan office. This often leads to higher productivity and greater job satisfaction. In addition, firms can reduce their office costs and recruit talented people who live too far away to travel in every day.

In my opinion, neither extreme is ideal. Letting staff work at home whenever they want could weaken teamwork, but insisting on full-time attendance ignores the real advantages of remote work. A hybrid arrangement, in which teams agree on two or three office days each week, allows people to collaborate in person while still enjoying flexibility.

In conclusion, although both views have merit, a balanced system that combines office and home working is likely to benefit employers and employees alike.`
    }
  },

  /* ---------------- SPEAKING ---------------- */
  speaking: {
    part1: [
      { topic: "Home", qs: ["Do you live in a house or an apartment?", "What do you like most about your home?", "Is there anything you would like to change about it?", "Do you plan to live there for a long time?"] },
      { topic: "Work or studies", qs: ["Do you work or are you a student?", "Why did you choose that job or subject?", "What is the most interesting part of it?", "Would you like to change your job in the future?"] },
      { topic: "Weekends", qs: ["What do you usually do at weekends?", "Do you prefer to spend weekends at home or going out?", "How were your weekends different when you were a child?", "Is there anything you would like to do at the weekend but can't?"] },
      { topic: "Food", qs: ["What kind of food do you like?", "Do you often cook at home?", "Is there any food you disliked as a child but like now?", "Do people in your country often eat out?"] },
      { topic: "Weather", qs: ["What is the weather like where you live?", "What is your favourite season?", "Does the weather ever affect your mood?", "Have you ever experienced extreme weather?"] },
      { topic: "Mobile phones", qs: ["How often do you use your phone?", "What do you mostly use it for?", "Could you live without a mobile phone for a week?", "Do you think children should have phones?"] }
    ],
    part2: [
      { id: "s1", card: "Describe a skill you learned as an adult.", points: ["what the skill is", "how you learned it", "how long it took you to learn", "and explain why you decided to learn it"], p3: ["Is it easier for children or adults to learn new skills?", "Which skills are most useful for finding a job today?", "Should employers pay for staff to learn new skills?"] },
      { id: "s2", card: "Describe a time you helped someone.", points: ["who you helped", "what the situation was", "how you helped", "and explain how you felt afterwards"], p3: ["Do people help their neighbours less than in the past?", "Should schools teach children to volunteer?", "Why do some people find it hard to ask for help?"] },
      { id: "s3", card: "Describe a place you would like to visit in the future.", points: ["where it is", "how you know about it", "what you would do there", "and explain why you want to go there"], p3: ["How has tourism changed in your country?", "What are the disadvantages of tourism for local people?", "Will people travel more or less in the future?"] },
      { id: "s4", card: "Describe a useful piece of advice you received.", points: ["who gave you the advice", "what the advice was", "when you received it", "and explain why it was useful"], p3: ["Who do young people usually ask for advice?", "Is advice from the internet reliable?", "Are older people always wiser than younger people?"] },
      { id: "s5", card: "Describe a journey that took longer than expected.", points: ["where you were going", "how you travelled", "why it took longer", "and explain how you felt about it"], p3: ["What causes traffic problems in cities?", "How could public transport be improved?", "Will working from home reduce traffic?"] },
      { id: "s6", card: "Describe a family celebration you enjoyed.", points: ["what the celebration was", "who was there", "what you did", "and explain why you enjoyed it"], p3: ["Are family celebrations becoming smaller?", "Why do some people prefer celebrating with friends?", "How do celebrations differ between generations?"] },
      { id: "s7", card: "Describe something you bought that you were happy with.", points: ["what it was", "where you bought it", "how much it cost", "and explain why you were happy with it"], p3: ["Do people buy too many things nowadays?", "Is online shopping better than going to shops?", "How does advertising influence what we buy?"] },
      { id: "s8", card: "Describe a person who works in a job that helps others.", points: ["who the person is", "what their job is", "how you know them", "and explain why their work is important"], p3: ["Which jobs deserve higher pay?", "Why do some people choose low-paid but rewarding work?", "Should young people do community service?"] }
    ]
  },

  /* ---------------- PRACTICE DRILLS ---------------- */
  drills: {
    dictation: {
      title: "Listening: spelling and numbers",
      intro: "Press play, listen, and type exactly what you hear. Names are spelled letter by letter, as in Part 1.",
      items: [
        { say: "My surname is Whitlock. W, H, I, T, L, O, C, K.", ans: ["whitlock"] },
        { say: "The reference number is 4 7 0 9 2.", ans: ["47092"] },
        { say: "It's on the twenty-third of September.", ans: ["23 september", "23rd september", "september 23", "september 23rd", "23/09", "23 sept"] },
        { say: "The fee is sixty-five pounds fifty.", ans: ["65.50", "£65.50", "6550"] },
        { say: "The postcode is S, W, 1, A, 2, B, P.", ans: ["sw1a2bp"] },
        { say: "I live on Kensal Street. K, E, N, S, A, L.", ans: ["kensal", "kensal street"] },
        { say: "Call me on 0 1 6 3 2, 9 6 0, 4 4 1.", ans: ["01632960441"] },
        { say: "The meeting is at a quarter to three.", ans: ["2.45", "2:45", "245", "quarter to three"] },
        { say: "The course costs one hundred and fifteen dollars.", ans: ["115", "$115"] },
        { say: "My email is p dot okoro at mail dot com.", ans: ["p.okoro@mail.com"] }
      ]
    },
    tfng: {
      title: "Reading: TRUE, FALSE or NOT GIVEN",
      intro: "Decide whether each statement agrees with the text (TRUE), contradicts it (FALSE), or is not covered (NOT GIVEN).",
      items: [
        { text: "The library is open from 9 am to 8 pm on weekdays and from 10 am to 4 pm on Saturdays. It is closed on Sundays.", q: "The library opens later on Saturdays than on weekdays.", ans: "TRUE" },
        { text: "The library is open from 9 am to 8 pm on weekdays and from 10 am to 4 pm on Saturdays. It is closed on Sundays.", q: "The library is busiest on Saturdays.", ans: "NOT GIVEN" },
        { text: "Staff may claim travel expenses for journeys over 20 miles, provided receipts are submitted within one month.", q: "Staff can claim for any journey, whatever the distance.", ans: "FALSE" },
        { text: "Staff may claim travel expenses for journeys over 20 miles, provided receipts are submitted within one month.", q: "Receipts must be submitted within a month.", ans: "TRUE" },
        { text: "The museum's new wing, which opened in May, displays objects donated by local families.", q: "The new wing was paid for by local families.", ans: "NOT GIVEN" },
        { text: "Tenants must give two months' notice in writing before leaving the property.", q: "A phone call is enough to end the tenancy.", ans: "FALSE" },
        { text: "Free parking is available for customers who spend more than £30 in the store.", q: "Customers who spend £50 can park for free.", ans: "TRUE" },
        { text: "The gym was refurbished last year and now has twice as many treadmills.", q: "The gym has more members since it was refurbished.", ans: "NOT GIVEN" }
      ]
    },
    tone: {
      title: "Writing: letter tone",
      intro: "Choose the tone each sentence fits best: formal, semi-formal or informal.",
      items: [
        { q: "I am writing to express my dissatisfaction with the service I received.", ans: "Formal" },
        { q: "Guess what? I've finally got tickets for the concert!", ans: "Informal" },
        { q: "I hope you don't mind me writing to you about the noise.", ans: "Semi-formal" },
        { q: "I would be grateful if you could refund the full amount.", ans: "Formal" },
        { q: "Can't wait to see you next week. It's going to be amazing!", ans: "Informal" },
        { q: "I wondered whether we could find a time to talk about the parking.", ans: "Semi-formal" },
        { q: "Please find attached a copy of my receipt.", ans: "Formal" },
        { q: "Thanks a million for looking after the cat!", ans: "Informal" }
      ]
    },
    vocab: {
      title: "Vocabulary: everyday collocations",
      intro: "Choose the word that completes each phrase most naturally.",
      items: [
        { q: "to ___ a complaint", opts: ["make", "do", "give"], ans: "make" },
        { q: "to ___ an appointment", opts: ["take", "book", "put"], ans: "book" },
        { q: "a ___ of time", opts: ["loss", "waste", "spend"], ans: "waste" },
        { q: "to ___ attention", opts: ["pay", "give", "take"], ans: "pay" },
        { q: "heavy ___", opts: ["rain", "wind", "sun"], ans: "rain" },
        { q: "to ___ a decision", opts: ["do", "make", "have"], ans: "make" },
        { q: "to ___ a deadline", opts: ["hit", "meet", "reach"], ans: "meet" },
        { q: "a ___ of living", opts: ["price", "cost", "value"], ans: "cost" },
        { q: "to ___ responsibility", opts: ["take", "make", "do"], ans: "take" },
        { q: "to ___ in touch", opts: ["stay", "hold", "get"], ans: "stay" }
      ]
    }
  },

  /* ---------------- LEARNING TRACKS ----------------
     Each day is a list of tasks: [text, action]. Actions: L:<lesson id>, D:<drill>, T:<test>, or "" for a task with no button. */
  tracks: {
    fast: {
      name: "Fast track", days: 5, pace: "About 3 hours a day",
      who: "Your test is within a week, or your English is already around band 6.5.",
      plan: [
        [["Learn the format and how bands are scored", "L:g1"], ["How scoring works and what band you need", "L:g2"], ["Listening lessons: Parts 1 to 4", "L:l1"], ["Spelling and numbers drill", "D:dictation"], ["Listening section, 30 minutes, then review every mistake", "T:listening"]],
        [["Reading lessons: scanning, TRUE FALSE NOT GIVEN, Section 3", "L:r1"], ["TRUE, FALSE or NOT GIVEN drill", "D:tfng"], ["Reading section, 60 minutes, no breaks", "T:reading"], ["Write down the paraphrases you missed in Reading", ""]],
        [["Writing lessons: letters, phrases, essays, marking", "L:w1"], ["Letter tone drill", "D:tone"], ["Writing section: a letter in 20 minutes and an essay in 40", "T:writing"], ["Compare your answers with the model answers", ""]],
        [["Speaking lessons: Parts 1, 2 and 3", "L:s1"], ["Vocabulary drill", "D:vocab"], ["Speaking test with recording, then listen back", "T:speaking"], ["Redo the Listening questions you got wrong, in practice mode", "T:listening"]],
        [["Test day checklist", "L:t1"], ["Full mock test: Listening, Reading and Writing back to back", "T:full"], ["Review the mock and list your 5 most common mistakes", ""], ["Rest, prepare your ID and sleep early", ""]]
      ]
    },
    medium: {
      name: "Medium track", days: 10, pace: "About 1.5 to 2 hours a day",
      who: "Your test is in 2 to 3 weeks and you want to cover every skill properly.",
      plan: [
        [["Test overview", "L:g1"], ["How scoring works", "L:g2"], ["Listening Part 1 lesson", "L:l1"], ["Spelling and numbers drill", "D:dictation"]],
        [["Listening Parts 2 and 3 lesson", "L:l2"], ["Listening Part 4 lesson", "L:l3"], ["Listening section, 30 minutes", "T:listening"]],
        [["Reading Sections 1 and 2 lesson", "L:r1"], ["TRUE, FALSE or NOT GIVEN lesson", "L:r2"], ["TRUE, FALSE or NOT GIVEN drill", "D:tfng"]],
        [["Reading Section 3 lesson", "L:r3"], ["Reading section, 60 minutes", "T:reading"], ["Review every Reading mistake", ""]],
        [["Writing Task 1 lesson", "L:w1"], ["Openings and closings lesson", "L:w2"], ["Letter tone drill", "D:tone"], ["Write a letter in 20 minutes", "T:writing"]],
        [["Writing Task 2 lesson", "L:w3"], ["How writing is marked", "L:w4"], ["Write an essay in 40 minutes and self-check it", "T:writing"]],
        [["Speaking Part 1 lesson", "L:s1"], ["Speaking Part 2 lesson", "L:s2"], ["Speaking Part 3 lesson", "L:s3"], ["Speaking test with recording", "T:speaking"]],
        [["Vocabulary drill", "D:vocab"], ["Listening again in practice mode, reading the transcripts", "T:listening"], ["Redo the Reading questions you got wrong", "T:reading"]],
        [["Full mock test: Listening, Reading and Writing", "T:full"], ["Review the mock and pick one focus skill", ""]],
        [["Test day checklist", "L:t1"], ["One more letter and essay in exactly 60 minutes", "T:writing"], ["Speaking test, then rest", "T:speaking"]]
      ]
    },
    slow: {
      name: "Slow track", days: 30, pace: "About 45 to 60 minutes a day",
      who: "Your test is a month or more away, or you are aiming for a big jump in band.",
      plan: [
        [["Test overview", "L:g1"], ["How scoring works", "L:g2"]],
        [["Listening Part 1 lesson", "L:l1"], ["Spelling and numbers drill", "D:dictation"]],
        [["Listening Parts 2 and 3 lesson", "L:l2"]],
        [["Listening Part 4 lesson", "L:l3"]],
        [["Listening section, 30 minutes, then review", "T:listening"]],
        [["Reading Sections 1 and 2 lesson", "L:r1"]],
        [["TRUE, FALSE or NOT GIVEN lesson", "L:r2"], ["TRUE, FALSE or NOT GIVEN drill", "D:tfng"]],
        [["Reading Section 3 lesson", "L:r3"]],
        [["Reading section, 60 minutes", "T:reading"]],
        [["Review Reading mistakes and note every paraphrase you missed", ""]],
        [["Writing Task 1 lesson", "L:w1"], ["Letter tone drill", "D:tone"]],
        [["Openings and closings lesson", "L:w2"], ["Write a formal letter in 20 minutes", "T:writing"]],
        [["Writing Task 2 lesson", "L:w3"], ["Plan three essays, 5 minutes each", ""]],
        [["How writing is marked", "L:w4"], ["Write a full essay in 40 minutes", "T:writing"]],
        [["Vocabulary drill", "D:vocab"], ["Write 10 sentences using the collocations", ""]],
        [["Speaking Part 1 lesson", "L:s1"], ["Record yourself answering Part 1 questions", "T:speaking"]],
        [["Speaking Part 2 lesson", "L:s2"], ["Two Part 2 cue cards with the timers", "T:speaking"]],
        [["Speaking Part 3 lesson", "L:s3"], ["Answer Part 3 questions for 45 to 60 seconds each", "T:speaking"]],
        [["Listening in practice mode, reading the transcripts", "T:listening"]],
        [["Reading Section 3 only, timed at 20 minutes", "T:reading"]],
        [["Write an informal and a semi-formal letter", "T:writing"]],
        [["Write an essay of a different question type", "T:writing"]],
        [["Full speaking test, recorded", "T:speaking"]],
        [["Redo any drill you scored under 80% on", "D:tfng"]],
        [["Full mock test: Listening, Reading and Writing", "T:full"]],
        [["Review the mock: list your 5 most common mistakes", ""]],
        [["A letter and an essay in exactly 60 minutes", "T:writing"]],
        [["Speaking test, then compare with your first recording", "T:speaking"]],
        [["Test day checklist", "L:t1"], ["Light revision of your mistake list", ""]],
        [["Rest, check your ID and test day details, sleep early", ""]]
      ]
    }
  }
};
