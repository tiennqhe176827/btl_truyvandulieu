# Phân tích 20 trường hợp trên test pilot



Nhận xét dựa trên AI đọc nội dung snapshot và ranking E1–E6. Đây không phải human adjudication; không sửa qrels và không dùng để thay hyperparameters của run đã khóa. Hạng 101 nghĩa là miss trong top 100.



## 1 who lives in the blue house in balamory

Query ID: `5125203672618500204` · Nhóm: bm25_hit_dense_miss

Hạng positive: E1=7, E2=101, E3=22, E4=11, E5=7, E6=3

E1 tìm được chunk có nhãn ở hạng 7, E2 không có trong top 100. Cả hai top 1 đều là phần giới thiệu màu sắc/nhân vật của cùng bài Balamory; positive mẫu là bảng Character–Actor–Job–House. Đây là lỗi phân biệt đoạn trong cùng tài liệu và cấu trúc bảng, không đơn thuần tìm sai chủ đề. Hard đưa positive lên 11, còn re-ranking đưa lên 3, nhưng top 1 vẫn chưa phải positive theo nhãn.

**Positive mẫu** — [Balamory](https://en.wikipedia.org//w/index.php?title=Balamory&oldid=807129679)

Character Actor Job House Song ( s ) Miss Hoolie Julie Wilson Nimmo Nursery teacher Green house Nursery Song : Everybody everyone Day off song : What do you want to do today ( Series 1 -- 2 ) Strike up the band ( Series 3 -- 4 ) Archie the Inventor Miles Jupp Inventor Pink castle I 'm Archie the Inventor ( Series 1 - 4 ) Great Inventions , Groovy Solutions ( Series 3 -- 4 ) Josie Jump Buki Akib ( series 1 - 2 ) Kasia Haddad ( Series 3 -- 4 ) Fitness instructor Yellow house Josie Jump is My Name ( Jump a Little Higher ) ( Series 1 - 4 ) Cheer You Up ( Series 3 -- 4 ) Edie McCredie Juliet Cadzow Bus driver Blue garage / house When I Honk My Horn ( Series 1 - 4 ) Let Me Take You on a Journey ( Series 3 -- 4

**E1 top 1** — [Balamory](https://en.wikipedia.org//w/index.php?title=Balamory&oldid=807129679)

There are eight central characters in Balamory . Each character wears a distinctive colour of clothing like pink or yellow , and lives in a house of the same colour like Archie lives in a pink castle , with the exception of Penny Pocket ( who shares the red house / shop with Suzie Sweet , and wears blue ) and PC Plum ( who lives in the white house but wears a police uniform ) . Each character also has one or more individual songs .

**E2 top 1** — [Balamory](https://en.wikipedia.org//w/index.php?title=Balamory&oldid=807129679)

There are eight central characters in Balamory . Each character wears a distinctive colour of clothing like pink or yellow , and lives in a house of the same colour like Archie lives in a pink castle , with the exception of Penny Pocket ( who shares the red house / shop with Suzie Sweet , and wears blue ) and PC Plum ( who lives in the white house but wears a police uniform ) . Each character also has one or more individual songs .

**E4 top 1** — [Balamory](https://en.wikipedia.org//w/index.php?title=Balamory&oldid=807129679)

There are eight central characters in Balamory . Each character wears a distinctive colour of clothing like pink or yellow , and lives in a house of the same colour like Archie lives in a pink castle , with the exception of Penny Pocket ( who shares the red house / shop with Suzie Sweet , and wears blue ) and PC Plum ( who lives in the white house but wears a police uniform ) . Each character also has one or more individual songs .

**E6 top 1** — [Balamory](https://en.wikipedia.org//w/index.php?title=Balamory&oldid=807129679)

There are eight central characters in Balamory . Each character wears a distinctive colour of clothing like pink or yellow , and lives in a house of the same colour like Archie lives in a pink castle , with the exception of Penny Pocket ( who shares the red house / shop with Suzie Sweet , and wears blue ) and PC Plum ( who lives in the white house but wears a police uniform ) . Each character also has one or more individual songs .



## 2 what do the films mean in high castle

Query ID: `-4482484688035625980` · Nhóm: bm25_hit_dense_miss

Hạng positive: E1=4, E2=11, E3=15, E4=51, E5=1, E6=5

Có hai tài liệu gần tên nhau: tiểu thuyết và bản TV. Top 1 E2/E4 nói về newsreel, Juliana và Trudy nên có nội dung sát câu hỏi, nhưng qrel nằm trong phần so sánh truyện và TV ở bài tiểu thuyết. Hard làm hạng nhãn giảm từ 11 xuống 51; RRF đưa lên 1, re-ranking lại đưa xuống 5. Cần thẩm định đoạn newsreel trước khi gọi toàn bộ Dense là trả lời sai.

**Positive mẫu** — [The Man in the High Castle](https://en.wikipedia.org//w/index.php?title=The_Man_in_the_High_Castle&oldid=835816521)

There are several major additional characters introduced by the television series and numerous narrative details and the plotline differ radically from the source novel . For example , the planned Nazi pre-emptive nuclear strike on Japan , `` Operation Dandelion , '' is apparently being prevented only by Hitler 's personal refusal to authorise it , leading Heydrich and the faction demanding pre-emptive war to plot the Führer 's assassination . In addition , Hawthorne Abendsen does not appear in the first season of the television version and The Grasshopper Lies Heavy is a series of newsreel films depicting multiple alternative realities rather than a novel ( although this idea may actually be borrowed from Dick 's later novel Valis which features a mysterious film depicting yet another dystopian alternative history of the USA ) . As of the Season 1 finale , these films are being tracked down by SS agents like Blake for dispatch to Hitler for an

**E1 top 1** — [The Man in the High Castle (TV series)](https://en.wikipedia.org//w/index.php?title=The_Man_in_the_High_Castle_(TV_series)&oldid=834421755)

In 2010 , it was announced that the BBC would co-produce a four - part TV adaptation of The Man in the High Castle for BBC One together with Headline Pictures , FremantleMedia Enterprises and Scott Free Films . Director Ridley Scott was to act as executive producer of the adaptation by Howard Brenton .

**E2 top 1** — [The Man in the High Castle (TV series)](https://en.wikipedia.org//w/index.php?title=The_Man_in_the_High_Castle_(TV_series)&oldid=857111958)

Jewish roots hidden to avoid extradition and death at the hands of the Nazis -- believes that the newsreel has no relation to real - life events . Juliana learns that Trudy was carrying the film to Canon City , Colorado , in the Neutral Zone , where she was going to meet someone . Juliana decides to travel there in Trudy 's place to find out what her half - sister 's mission was . When she arrives in Canon City , she encounters Joe Blake .

**E4 top 1** — [The Man in the High Castle (TV series)](https://en.wikipedia.org//w/index.php?title=The_Man_in_the_High_Castle_(TV_series)&oldid=816091741)

Jewish roots hidden in order to avoid extradition and death at the hands of the Nazis ) , believes that the newsreel has no relation to real - life events . Juliana learns Trudy was carrying the film to Canon City , Colorado , in the Neutral Zone , where she was going to meet someone . Juliana decides to travel there in Trudy 's place to find out what her half - sister 's mission was . When she arrives in Canon City , she encounters Joe Blake .

**E6 top 1** — [The Man in the High Castle](https://en.wikipedia.org//w/index.php?title=The_Man_in_the_High_Castle&oldid=835816521)

Briefly , The Man in the High Castle is a `` fictional picture of a world divided by Germany and Japan , victors of the second World War '' .



## 3 who played ricky in secret life of the american teenager

Query ID: `802677011826729357` · Nhóm: bm25_hit_dense_miss

Hạng positive: E1=2, E2=33, E3=4, E4=2, E5=1, E6=1

Positive trong bài Daren Kagasoff nêu rõ diễn viên đóng Ricky Underwood. E2 ưu tiên bảng tóm tắt tập mùa 3 có Ricky nhưng thiếu quan hệ diễn viên–vai diễn, nên positive ở hạng 33. Hard nâng positive lên 2; Cross-Encoder đưa chính đoạn giới thiệu Daren lên top 1. Đây là ví dụ quan hệ thực thể quan trọng hơn tần suất nhắc tên nhân vật.

**Positive mẫu** — [Daren Kagasoff](https://en.wikipedia.org//w/index.php?title=Daren_Kagasoff&oldid=819507041)

Daren Maxwell Kagasoff ( KA - guh - sawf ) ( born September 16 , 1987 ) is an American actor . He is known for starring as Ricky Underwood on the ABC Family teen drama series The Secret Life of the American Teenager from 2008 to 2013 .

**E1 top 1** — [Daren Kagasoff](https://en.wikipedia.org//w/index.php?title=Daren_Kagasoff&oldid=819507041)

Year Award Work Result 2009 Teen Choice Award Choice TV Breakout Star : Male The Secret Life of the American Teenager Nominated 2009 Teen Choice Award Choice Summer TV Star : Male The Secret Life of the American Teenager Won Teen Choice Award Choice TV Actor : Drama The Secret Life of the American Teenager Nominated Teen Choice Award Teen Choice Award The Secret Life of the American Teenager Nominated 2011 Teen Choice Award Choice TV Actor : Drama The Secret Life of the American Teenager Nominated 2012 Teen Choice Award Choice Summer TV Star : Male The Secret Life of the American Teenager Nominated

**E2 top 1** — [The Secret Life of the American Teenager (season 3)](https://en.wikipedia.org//w/index.php?title=The_Secret_Life_of_the_American_Teenager_(season_3)&oldid=828616345)

Paul Perlove May 2 , 2011 ( 2011 - 05 - 02 ) 2.11 No one is happy about Amy 's plans to move in with Ricky -- including Ricky . Leo encourages Ricky to think about college , and Anne accuses Amy of rushing things with Ricky as a way of competing with Ben and Adrian . Madison is uneasy with Jack 's decision not to have sex with her , and Grace asks her mother for a sleepover with Grant . Amy , on the night she and John were supposed to move in , goes over to Ricky 's place only to tell him she is n't ready to move in with him , and they discuss how to work their way up to eventually living together . The episode ends with Ricky telling Amy that he loves her and she reciprocates the statement . 68 21 `` Young at Heart '' Keith Truesdell Brenda Hampton May

**E4 top 1** — [The Secret Life of the American Teenager (season 3)](https://en.wikipedia.org//w/index.php?title=The_Secret_Life_of_the_American_Teenager_(season_3)&oldid=828616345)

Ricky that he and Bunny both would like to offer his mother a job . He suggests that Ricky ask Ruben a favor , to see if he can help with the process at all . Meanwhile , George plans a romantic date for Anne , but after she leaves to care for a sick Mimsy , George and Ashley spend dinner talking about her feelings for Ricky . At the same time , Ben insists upon going out with Grace , and Ricky asks Ruben if his mother could appeal her case . Amy reaches out to Adrian , asking if her offer of friendship still stands . Ashley talks to Ricky about Amy , when he tells her that Amy 's the only person he cares about , besides John , leaving her heartbroken . 56 9 `` Chicken Little '' Keith Truesdell Brenda Hampton August 2 , 2010 ( 2010 - 08 - 02 ) 2.71 Ashley

**E6 top 1** — [Daren Kagasoff](https://en.wikipedia.org//w/index.php?title=Daren_Kagasoff&oldid=819507041)

Daren Maxwell Kagasoff ( KA - guh - sawf ) ( born September 16 , 1987 ) is an American actor . He is known for starring as Ricky Underwood on the ABC Family teen drama series The Secret Life of the American Teenager from 2008 to 2013 .



## 4 why did government sponsored surveys and land acts encourage migration to the west

Query ID: `2830819918714597917` · Nhóm: bm25_hit_dense_miss

Hạng positive: E1=6, E2=21, E3=25, E4=40, E5=12, E6=18

BM25 top 1 bị các từ government và migration kéo sang di cư Trung Quốc, dù vẫn tìm positive Homestead Acts ở hạng 6. Dense chọn Westward Expansion Trails, nhắc các đạo luật và di cư về phía Tây, có khả năng là bằng chứng thay thế chưa được gán nhãn. Theo qrels, E2 hạng 21 và Hard hạng 40; không thể kết luận đoạn Dense hoàn toàn không liên quan chỉ từ metric.

**Positive mẫu** — [Homestead Acts](https://en.wikipedia.org//w/index.php?title=Homestead_Acts&oldid=815139338)

The Homestead Acts were several United States federal laws that gave an applicant ownership of land , typically called a `` homestead , '' at no cost . In all , more than 270 million acres of public land , or nearly 10 % of the total area of the U.S. , was given away free to 1.6 million homesteaders ; most of the homesteads were west of the Mississippi River .

**E1 top 1** — [Migration in China](https://en.wikipedia.org//w/index.php?title=Migration_in_China&oldid=819517857)

Early in 2003 , China has issued an announcement on migration management and pays much attention on migrant children 's education . The government mainly focused on possible financial reform , encouraged public schools to admit more migrant children , forbade extra fees and sponsored migrant - sponsored schools . The announcement noted equal access to education , elimination of sponsorship fees and the government funding for migrant - sponsored schools . In September 2003 , a joint directive declared that urban governments and public schools should be responsible for migrant children 's equal access to education .

**E2 top 1** — [Westward Expansion Trails](https://en.wikipedia.org//w/index.php?title=Westward_Expansion_Trails&oldid=821149083)

west , including the Oregon Trail , California Trail , and Mormon Trail . After the end of the Mexican -- American War in 1849 , vast new American conquests again enticed mass immigration . Legislation like the Donation Land Claim Act and significant events like the California Gold Rush further lured colonists to travel overland to the west .

**E4 top 1** — [Westward Expansion Trails](https://en.wikipedia.org//w/index.php?title=Westward_Expansion_Trails&oldid=821149083)

west , including the Oregon Trail , California Trail , and Mormon Trail . After the end of the Mexican -- American War in 1849 , vast new American conquests again enticed mass immigration . Legislation like the Donation Land Claim Act and significant events like the California Gold Rush further lured colonists to travel overland to the west .

**E6 top 1** — [United States Postal Service](https://en.wikipedia.org//w/index.php?title=United_States_Postal_Service&oldid=866441760)

The postal system played a crucial role in national expansion . It facilitated expansion into the West by creating an inexpensive , fast , convenient communication system . Letters from early settlers provided information and boosterism to encourage increased migration to the West , helped scattered families stay in touch and provide assistance , assisted entrepreneurs in finding business opportunities , and made possible regular commercial relationships between merchants in the west and wholesalers and factories back east . The postal service likewise assisted the Army in expanding control over the vast western territories . The widespread circulation of important newspapers by mail , such as the New York Weekly Tribune , facilitated coordination among politicians in different states . The postal service helped integrate established areas with the frontier , creating a spirit of nationalism and providing a necessary infrastructure .



## 5 what events occurred in the fighting at seas and near the great lakes

Query ID: `-5985324559461021991` · Nhóm: dense_hit_bm25_miss

Hạng positive: E1=101, E2=5, E3=6, E4=19, E5=40, E6=40

E2 xác định đúng chủ đề Battle of Lake Erie, trong khi BM25 top 1 là lịch sử địa chất Bắc Mỹ, khớp từ địa lý nhưng lệch sự kiện hải chiến. Positive mô tả trận đánh năm 1813 và kết quả giữa hai hải quân. Hard đẩy positive từ 5 xuống 19; fusion đẩy xuống 40. E6 chỉ chấm top 30 nên không thể đưa positive hạng 40 lên đầu.

**Positive mẫu** — [Battle of Lake Erie](https://en.wikipedia.org//w/index.php?title=Battle_of_Lake_Erie&oldid=799568331)

The Battle of Lake Erie , sometimes called the Battle of Put - in - Bay , was fought on 10 September 1813 , in Lake Erie off the coast of Ohio during the War of 1812 . Nine vessels of the United States Navy defeated and captured six vessels of the British Royal Navy . This ensured American control of the lake for the rest of the war , which in turn allowed the Americans to recover Detroit and win the Battle of the Thames to break the Indian confederation of Tecumseh . It was one of the biggest naval battles of the War of 1812 .

**E1 top 1** — [North America](https://en.wikipedia.org//w/index.php?title=North_America&oldid=834315373)

as its own continent during the mid-Cretaceous period . The Rockies and other western mountain ranges began forming around this time from a period of mountain building called the Laramide orogeny , between 80 and 55 million years ago . The formation of the Isthmus of Panama that connected the continent to South America arguably occurred approximately 12 to 15 million years ago , and the Great Lakes ( as well as many other northern freshwater lakes and rivers ) were carved by receding glaciers about 10,000 years ago .

**E2 top 1** — [Battle of Lake Erie](https://en.wikipedia.org//w/index.php?title=Battle_of_Lake_Erie&oldid=799568331)

The court - martial of Captain Barclay and his surviving officers determined that the Captain , his officers and men had `` conducted themselves in the most gallant manner '' and found that the defeat was the result of American superiority , an insufficient number of able seamen and the early fall of superior officers in the action .

**E4 top 1** — [Battle of Lake Erie](https://en.wikipedia.org//w/index.php?title=Battle_of_Lake_Erie&oldid=799568331)

The court - martial of Captain Barclay and his surviving officers determined that the Captain , his officers and men had `` conducted themselves in the most gallant manner '' and found that the defeat was the result of American superiority , an insufficient number of able seamen and the early fall of superior officers in the action .

**E6 top 1** — [Battle of Lake Erie](https://en.wikipedia.org//w/index.php?title=Battle_of_Lake_Erie&oldid=799568331)

Of the vessels involved , the three most battered ( the American brig Lawrence and the British ships Detroit and Queen Charlotte ) were converted into hospital ships . A gale swept the lake on 13 September and dismasted Detroit and Queen Charlotte , further shattering the already battered ships . Once the wounded had been ferried to Erie , Lawrence was restored to service for 1814 , but the two British ships were effectively reduced to hulks .



## 6 what is the largest bill in american money

Query ID: `-4206190509773458361` · Nhóm: dense_hit_bm25_miss

Hạng positive: E1=101, E2=3, E3=3, E4=14, E5=30, E6=3

Từ bill được dùng với nghĩa tiền giấy, trong khi BM25 ưu tiên một đoạn về nguồn tài trợ trong lịch sử dân quyền. Dense chọn đúng bài Large denominations of United States currency nhưng ưu tiên đoạn giao dịch tài chính thay vì đoạn qrel mở đầu. Positive E2 hạng 3, Hard hạng 14; re-ranking đưa trở lại 3. Cần phân biệt mệnh giá từng lưu hành với mệnh giá phát hành trong snapshot, không suy ra đáp án hiện tại từ ranking.

**Positive mẫu** — [Large denominations of United States currency](https://en.wikipedia.org//w/index.php?title=Large_denominations_of_United_States_currency&oldid=834172209)

Large denominations of United States currency greater than $100 were circulated by the United States Treasury until 1969 . Since then , U.S. dollar banknotes have only been issued in seven denominations : $1 , $2 , $5 , $10 , $20 , $50 , and $100 .

**E1 top 1** — [African-American civil rights movement (1865–1896)](https://en.wikipedia.org//w/index.php?title=African-American_civil_rights_movement_(1865%E2%80%931896)&oldid=827848494)

Much philanthropy from rich Northerners focused on the education of blacks in the South . By far the largest early funding came from the Peabody Education Fund . The money was donated by George Peabody , originally of Massachusetts , who made a fortune in finance in Baltimore and London . He gave $3.5 million to `` encourage the intellectual , moral , and industrial education of the destitute children of the Southern States . ''

**E2 top 1** — [Large denominations of United States currency](https://en.wikipedia.org//w/index.php?title=Large_denominations_of_United_States_currency&oldid=834172209)

For the most part , these bills were used by banks and the Federal government for large financial transactions . This was especially true for gold certificates from 1865 to 1934 . However , for the most part , the introduction of an electronic money system has made large - scale cash transactions obsolete . When combined with concerns about counterfeiting and the use of cash in unlawful activities such as the illegal drug trade and money laundering , it is unlikely that the U.S. government will re-issue large denomination currency in the near future , despite the amount of inflation that has occurred since 1969 ( a $500 bill is now worth less , in real terms , than a $100 bill was worth in 1969 ) . According to the U.S. Department of Treasury website , `` The present denominations of our currency in production are $1 , $2 , $5 , $10 , $20 , $50 and

**E4 top 1** — [Large denominations of United States currency](https://en.wikipedia.org//w/index.php?title=Large_denominations_of_United_States_currency&oldid=834172209)

For the most part , these bills were used by banks and the Federal government for large financial transactions . This was especially true for gold certificates from 1865 to 1934 . However , for the most part , the introduction of an electronic money system has made large - scale cash transactions obsolete . When combined with concerns about counterfeiting and the use of cash in unlawful activities such as the illegal drug trade and money laundering , it is unlikely that the U.S. government will re-issue large denomination currency in the near future , despite the amount of inflation that has occurred since 1969 ( a $500 bill is now worth less , in real terms , than a $100 bill was worth in 1969 ) . According to the U.S. Department of Treasury website , `` The present denominations of our currency in production are $1 , $2 , $5 , $10 , $20 , $50 and

**E6 top 1** — [Large denominations of United States currency](https://en.wikipedia.org//w/index.php?title=Large_denominations_of_United_States_currency&oldid=834172209)

The Federal Reserve began taking high - denomination currency out of circulation ( destroying large bills received by banks ) in 1969 . As of May 30 , 2009 , only 336 $10,000 bills were known to exist ; 342 remaining $5,000 bills ; and 165,372 remaining $1,000 bills . Due to their rarity , collectors often pay considerably more than the face value of the bills to acquire them . Some are in museums in other parts of the world .



## 7 when is the next scandal episode coming out

Query ID: `-8129143127887276431` · Nhóm: dense_hit_bm25_miss

Hạng positive: E1=101, E2=9, E3=7, E4=1, E5=5, E6=7

Đây là câu hỏi phụ thuộc thời điểm. Nhãn nằm trong bảng lịch phát sóng mùa 7 của snapshot, còn E2 top 1 là phần tổng quan số tập. Hard tìm chunk bảng có nhãn ở top 1, nhưng Cross-Encoder ưu tiên bảng tổng quan các mùa và positive thành hạng 7. Kết quả chỉ phản ánh nhãn lịch sử trong corpus, không phải lịch phát sóng mới nhất vào ngày chạy dự án.

**Positive mẫu** — [List of Scandal episodes](https://en.wikipedia.org//w/index.php?title=List_of_Scandal_episodes&oldid=821580194)

No . overall No. in season Title Directed by Written by Original air date Prod . code U.S. viewers ( millions ) 107 `` Watch Me '' Jann Turner Shonda Rhimes October 5 , 2017 ( 2017 - 10 - 05 ) 701 5.52 108 `` Pressing the Flesh '' Tony Goldwyn Matt Byrne October 12 , 2017 ( 2017 - 10 - 12 ) 702 5.00 109 `` Day 101 '' Scott Foley Zahir McGhee October 19 , 2017 ( 2017 - 10 - 19 ) 703 4.70 110 `` Lost Girls '' Nicole Rubio Ameni Rozsa & Austin Guzman October 26 , 2017 ( 2017 - 10 - 26 ) 704 4.88 111 5 `` Adventures in Babysitting '' Oliver Bokelberg Serveriano Canales & Tia Napolitano November 2 , 2017 ( 2017 - 11 - 02 ) 705 4.89 112 6 `` Vampires and Bloodsuckers '' Jann Turner Chris Van Dusen & Tia Napolitano November 9 , 2017

**E1 top 1** — [I Don't Know Why](https://en.wikipedia.org//w/index.php?title=I_Don%27t_Know_Why&oldid=799069141)

The song was featured on an episode of ABC 's Scandal entitled `` Whiskey , Tango , Foxtrot '' .

**E2 top 1** — [List of Scandal episodes](https://en.wikipedia.org//w/index.php?title=List_of_Scandal_episodes&oldid=821580194)

As of January 18 , 2018 , 114 episodes of Scandal have aired , including one special . On February 10 , 2017 , the show was renewed for a seventh season consisting of 18 episodes . It was later announced it will be the final season .

**E4 top 1** — [List of Scandal episodes](https://en.wikipedia.org//w/index.php?title=List_of_Scandal_episodes&oldid=821580194)

November 2 , 2017 ( 2017 - 11 - 02 ) 705 4.89 112 6 `` Vampires and Bloodsuckers '' Jann Turner Chris Van Dusen & Tia Napolitano November 9 , 2017 ( 2017 - 11 - 09 ) 706 5.00 113 7 `` Something Borrowed '' Sharat Raju Mark Fish November 16 , 2017 ( 2017 - 11 - 16 ) 707 4.97 114 8 `` Robin '' Daryn Okada Juan Carlos Fernandez January 18 , 2018 ( 2018 - 01 - 18 ) 709 5.17 115 9 `` Good People '' Nzingha Stewart Shonda Rhimes , Jess Brownell & Nicholas Nardini January 25 , 2018 ( 2018 - 01 - 25 ) 708 TBD 116 10 `` The People v. Olivia Pope '' TBA TBA February 1 , 2018 ( 2018 - 02 - 01 ) 710 TBD 117 11 `` Army of One '' TBA TBA February 8 , 2018 ( 2018 - 02 - 08 )

**E6 top 1** — [List of Scandal episodes](https://en.wikipedia.org//w/index.php?title=List_of_Scandal_episodes&oldid=821580194)

) May 12 , 2016 ( 2016 - 05 - 12 ) 16 10.68 6 16 January 26 , 2017 ( 2017 - 01 - 26 ) May 18 , 2017 ( 2017 - 05 - 18 ) 30 8.16 7 18 October 5 , 2017 ( 2017 - 10 - 05 ) April 19 , 2018 ( 2018 - 04 - 19 ) N / A N / A



## 8 where are most nutrients absorbed in the human digestive tract

Query ID: `5704535453361095916` · Nhóm: dense_hit_bm25_miss

Hạng positive: E1=46, E2=6, E3=6, E4=13, E5=21, E6=6

Positive là đoạn giới thiệu Small intestine. E2 tìm positive hạng 6; Hard hạ xuống 13 và ưu tiên mô tả đường đi thức ăn trong Human digestive system. Một số đoạn top 1 khác nhắc jejunum, ileum hoặc hấp thu chất dinh dưỡng nhưng không cùng ID qrel. Đây là ví dụ nhãn thiếu ở các bài liên quan có thể phạt một passage hữu ích; cần đọc đủ đoạn trước khi gán nhãn bổ sung.

**Positive mẫu** — [Small intestine](https://en.wikipedia.org//w/index.php?title=Small_intestine&oldid=837499657)

The small intestine or small bowel is the part of the gastrointestinal tract between the stomach and the large intestine , and is where most of the end absorption of food takes place . The small intestine has three distinct regions -- the duodenum , jejunum , and ileum . The duodenum is the shortest part of the small intestine and is where preparation for absorption begins . It also receives bile and pancreatic juice through the pancreatic duct , controlled by the sphincter of Oddi . The primary function of the small intestine is the absorption of nutrients and minerals from food , using small finger - like protrusions called villi .

**E1 top 1** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

The suspensory muscle marks the end of the duodenum and the division between the upper gastrointestinal tract and the lower GI tract . The digestive tract continues as the jejunum which continues as the ileum . The jejunum , the midsection of the small intestine contains circular folds , flaps of doubled mucosal membrane which partially encircle and sometimes completely encircle the lumen of the intestine . These folds together with villi serve to increase the surface area of the jejunum enabling an increased absorption of digested sugars , amino acids and fatty acids into the bloodstream . The circular folds also slow the passage of food giving more time for nutrients to be absorbed .

**E2 top 1** — [Small intestine](https://en.wikipedia.org//w/index.php?title=Small_intestine&oldid=837499657)

Iron is absorbed in the duodenum . Vitamin B12 and bile salts are absorbed in the terminal ileum . Water is absorbed by osmosis and lipids by passive diffusion throughout the small intestine .

**E4 top 1** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

The pylorus , the lowest section of the stomach which attaches to the duodenum via the pyloric canal , contains countless glands which secrete digestive enzymes including gastrin . After an hour or two , a thick semi-liquid called chyme is produced . When the pyloric sphincter , or valve opens , chyme enters the duodenum where it mixes further with digestive enzymes from the pancreas , and then passes through the small intestine , where digestion continues . When the chyme is fully digested , it is absorbed into the blood . 95 % of absorption of nutrients occurs in the small intestine . Water and minerals are reabsorbed back into the blood in the colon of the large intestine , where the environment is slightly acidic . Some vitamins , such as biotin and vitamin K produced by bacteria in the gut flora of the colon are also absorbed .

**E6 top 1** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

The last part of the small intestine is the ileum . This also contains villi and vitamin B12 ; bile acids and any residue nutrients are absorbed here . When the chyme is exhausted of its nutrients the remaining waste material changes into the semi-solids called feces , which pass to the large intestine , where bacteria in the gut flora further break down residual proteins and starches .



## 9 who painted the ceiling of the florence cathedral

Query ID: `-4066663322214191458` · Nhóm: fine_tuning_improved

Hạng positive: E1=18, E2=30, E3=14, E4=3, E5=5, E6=1

Các phương pháp cùng truy xuất Florence Cathedral nhưng dễ lẫn tranh tường, tượng đài với phần trang trí mái vòm. E2 top 1 là giới thiệu các tác phẩm nghệ thuật nói chung; Hard top 1 vẫn là mô tả tranh các condottieri. Tuy nhiên positive về mái vòm được nâng từ hạng 30 lên 3, rồi E6 đưa lên 1. Cải thiện ở đây là chọn đúng phần trong một tài liệu nhiều tác phẩm.

**Positive mẫu** — [Florence Cathedral](https://en.wikipedia.org//w/index.php?title=Florence_Cathedral&oldid=803537729)

It was suggested that the interior of the 45 metre ( 147 ft ) wide dome should be covered with a mosaic decoration to make the most of the available light coming through the circular windows of the drum and through the lantern . Brunelleschi had proposed the vault to glimmer with resplendent gold , but his death in 1446 put an end to this project , and the walls of the dome were whitewashed . Grand Duke Cosimo I de ' Medici decided to have the dome painted with a representation of The Last Judgment . This enormous work , 3,600 metres2 ( 38 750 ft2 ) of painted surface , was started in 1568 by Giorgio Vasari and Federico Zuccari and would last till 1579 . The upper portion , near the lantern , representing The 24 Elders of Apoc. 4 was finished by Vasari before his death in 1574 . Federico Zuccari and a number of collaborators

**E1 top 1** — [Florence Cathedral](https://en.wikipedia.org//w/index.php?title=Florence_Cathedral&oldid=803537729)

Dante Before the City of Florence by Domenico di Michelino ( 1465 ) . This painting is especially interesting because it shows us , apart from scenes of the Divine Comedy , a view on Florence in 1465 , a Florence such as Dante himself could not have seen in his time . Funerary Monument to Sir John Hawkwood by Paolo Uccello ( 1436 ) . This almost monochrome fresco , transferred to canvas in the 19th century , is painted in terra verde , a color closest to the patina of bronze . Equestrian statue of Niccolò da Tolentino by Andrea del Castagno ( 1456 ) . This fresco , transferred on canvas in the 19th century , in the same style as the previous one , is painted in a color resembling marble . However , it is more richly decorated and gives more the impression of movement . Both frescoes portray the condottieri as heroic figures riding

**E2 top 1** — [Florence Cathedral](https://en.wikipedia.org//w/index.php?title=Florence_Cathedral&oldid=803537729)

As this cathedral was built with funds from the public , some important works of art in this church honour illustrious men and military leaders of Florence :

**E4 top 1** — [Florence Cathedral](https://en.wikipedia.org//w/index.php?title=Florence_Cathedral&oldid=803537729)

is painted in a color resembling marble . However , it is more richly decorated and gives more the impression of movement . Both frescoes portray the condottieri as heroic figures riding triumphantly . Both painters had problems when applying in painting the new rules of perspective to foreshortening : they used two unifying points , one for the horse and one for the pedestal , instead a single unifying point . Busts of Giotto ( by Benedetto da Maiano ) , Brunelleschi ( by Buggiano - 1447 ) , Marsilio Ficino , and Antonio Squarcialupi ( a most famous organist ) . These busts all date from the 15th and the 16th centuries .

**E6 top 1** — [Florence Cathedral](https://en.wikipedia.org//w/index.php?title=Florence_Cathedral&oldid=803537729)

It was suggested that the interior of the 45 metre ( 147 ft ) wide dome should be covered with a mosaic decoration to make the most of the available light coming through the circular windows of the drum and through the lantern . Brunelleschi had proposed the vault to glimmer with resplendent gold , but his death in 1446 put an end to this project , and the walls of the dome were whitewashed . Grand Duke Cosimo I de ' Medici decided to have the dome painted with a representation of The Last Judgment . This enormous work , 3,600 metres2 ( 38 750 ft2 ) of painted surface , was started in 1568 by Giorgio Vasari and Federico Zuccari and would last till 1579 . The upper portion , near the lantern , representing The 24 Elders of Apoc. 4 was finished by Vasari before his death in 1574 . Federico Zuccari and a number of collaborators



## 10 where in the constitution is the concept of federalism established

Query ID: `-4843437099290518220` · Nhóm: fine_tuning_improved

Hạng positive: E1=23, E2=29, E3=15, E4=12, E5=13, E6=16

Positive nói Hiến pháp Hoa Kỳ không định nghĩa federalism trong một mục riêng mà phân bố quyền hạn. E2/E4 top 1 chỉ định nghĩa federalism nói chung; E6 thậm chí ưu tiên Hiến pháp Ấn Độ. Hard cải thiện hạng qrel từ 29 lên 12 nhưng vẫn miss@10. Câu hỏi cần ngữ cảnh pháp hệ và nhận diện mệnh đề phủ định, không chỉ khớp constitution và federalism.

**Positive mẫu** — [Federalism](https://en.wikipedia.org//w/index.php?title=Federalism&oldid=821258052)

Because the states were preexisting political entities , the U.S. Constitution did not need to define or explain federalism in any one section but it often mentions the rights and responsibilities of state governments and state officials in relation to the federal government . The federal government has certain express powers ( also called enumerated powers ) which are powers spelled out in the Constitution , including the right to levy taxes , declare war , and regulate interstate and foreign commerce . In addition , the Necessary and Proper Clause gives the federal government the implied power to pass any law `` necessary and proper '' for the execution of its express powers . Other powers -- the reserved powers -- are reserved to the people or the states . The power delegated to the federal government was significantly expanded by the Supreme Court decision in McCulloch v. Maryland ( 1819 ) , amendments to the Constitution following the

**E1 top 1** — [Federalism](https://en.wikipedia.org//w/index.php?title=Federalism&oldid=821258052)

The Government of India ( referred to as the Union Government ) was established by the Constitution of India , and is the governing authority of a federal union of 29 states and 7 union territories .

**E2 top 1** — [Federalism](https://en.wikipedia.org//w/index.php?title=Federalism&oldid=821258052)

Modern federalism is a system based upon democratic rules and institutions in which the power to govern is shared between national and provincial / state governments . The term federalist describes several political beliefs around the world depending on context .

**E4 top 1** — [Federalism](https://en.wikipedia.org//w/index.php?title=Federalism&oldid=821258052)

Modern federalism is a system based upon democratic rules and institutions in which the power to govern is shared between national and provincial / state governments . The term federalist describes several political beliefs around the world depending on context .

**E6 top 1** — [Federalism](https://en.wikipedia.org//w/index.php?title=Federalism&oldid=821258052)

The Government of India ( referred to as the Union Government ) was established by the Constitution of India , and is the governing authority of a federal union of 29 states and 7 union territories .



## 11 in what part of the digestive tube do you expect the initial digestion of starch

Query ID: `-2898557982435101429` · Nhóm: fine_tuning_improved

Hạng positive: E1=12, E2=62, E3=62, E4=49, E5=15, E6=3

Positive gắn oral mucosa, salivary glands, amylase với chuyển starch thành maltose. Top 1 Dense đã nói giai đoạn tiêu hóa đầu tại miệng nhưng chưa phải chunk có nhãn; Hard chỉ nâng qrel từ 62 lên 49. RRF đưa qrel vào top 30 ở hạng 15 và Cross-Encoder nâng lên 3. Đây là trường hợp fusion mở được tập ứng viên để re-ranking phát huy tác dụng.

**Positive mẫu** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

Within the oral mucosa ( a mucous membrane ) lining the mouth and also on the tongue and palates and mouth floor , are the minor salivary glands ; their secretions are mainly mucous and are innervated by the facial nerve ( the seventh cranial nerve ) . The glands also secrete amylase a first stage in the breakdown of food acting on the carbohydrate in the food to transform the starch content into maltose . There are other glands on the surface of the tongue that encircle taste buds on the back part of the tongue and these also produce lingual lipase . Lipase is a digestive enzyme that catalyses the hydrolysis of lipids ( fats ) . These glands are termed Von Ebner 's glands which have also been shown to have another function in the secretion of histatins which offer an early defense ( outside of the immune system ) against microbes in food , when it

**E1 top 1** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

Saliva moistens and softens food , and along with the chewing action of the teeth , transforms the food into a smooth bolus . The bolus is further helped by the lubrication provided by the saliva in its passage from the mouth into the esophagus . Also of importance is the presence in saliva of the digestive enzymes amylase and lipase . Amylase starts to work on the starch in carbohydrates , breaking it down into the simple sugars of maltose and dextrose that can be further broken down in the small intestine . Saliva in the mouth can account for 30 % of this initial starch digestion . Lipase starts to work on breaking down fats . Lipase is further produced in the pancreas where it is released to continue this digestion of fats . The presence of salivary lipase is of prime importance in young babies whose pancreatic lipase has yet to be developed .

**E2 top 1** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

Food enters the mouth where the first stage in the digestive process takes place , with the action of the tongue and the secretion of saliva . The tongue is a fleshy and muscular sensory organ , and the very first sensory information is received via the taste buds in the papillae on its surface . If the taste is agreeable , the tongue will go into action , manipulating the food in the mouth which stimulates the secretion of saliva from the salivary glands . The liquid quality of the saliva will help in the softening of the food and its enzyme content will start to break down the food whilst it is still in the mouth . The first part of the food to be broken down is the starch of carbohydrates ( by the enzyme amylase in the saliva ) .

**E4 top 1** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

Food enters the mouth where the first stage in the digestive process takes place , with the action of the tongue and the secretion of saliva . The tongue is a fleshy and muscular sensory organ , and the very first sensory information is received via the taste buds in the papillae on its surface . If the taste is agreeable , the tongue will go into action , manipulating the food in the mouth which stimulates the secretion of saliva from the salivary glands . The liquid quality of the saliva will help in the softening of the food and its enzyme content will start to break down the food whilst it is still in the mouth . The first part of the food to be broken down is the starch of carbohydrates ( by the enzyme amylase in the saliva ) .

**E6 top 1** — [Human digestive system](https://en.wikipedia.org//w/index.php?title=Human_digestive_system&oldid=838545362)

Saliva moistens and softens food , and along with the chewing action of the teeth , transforms the food into a smooth bolus . The bolus is further helped by the lubrication provided by the saliva in its passage from the mouth into the esophagus . Also of importance is the presence in saliva of the digestive enzymes amylase and lipase . Amylase starts to work on the starch in carbohydrates , breaking it down into the simple sugars of maltose and dextrose that can be further broken down in the small intestine . Saliva in the mouth can account for 30 % of this initial starch digestion . Lipase starts to work on breaking down fats . Lipase is further produced in the pancreas where it is released to continue this digestion of fats . The presence of salivary lipase is of prime importance in young babies whose pancreatic lipase has yet to be developed .



## 12 when was the first australian prime minister elected

Query ID: `2899508417890381443` · Nhóm: fine_tuning_improved

Hạng positive: E1=101, E2=13, E3=2, E4=2, E5=30, E6=8

Positive mẫu là bảng nhiệm kỳ thủ tướng có Edmund Barton. Top 1 Dense lại là đoạn phân biệt ngày thành lập liên bang với thời điểm bầu quốc hội, tức vẫn rất liên quan nhưng không cùng qrel. Fine-tuning đưa chunk có nhãn từ hạng 13 lên 2. Cần thẩm định liệu đoạn giải thích có trả lời tốt hơn bảng hay không; tăng metric chưa tự động đồng nghĩa tăng tính đúng của câu trả lời cuối.

**Positive mẫu** — [Prime Minister of Australia](https://en.wikipedia.org//w/index.php?title=Prime_Minister_of_Australia&oldid=838312646)

No . Name ( birth -- death ) Portrait Party Term of office Electorate served Elections won Ministry Ref Sir Edmund Barton ( 1849 -- 1920 ) Protectionist 1 January 1901 24 September 1903 Hunter , NSW , 1901 -- 1903 ( resigned ) 1901 Barton Alfred Deakin ( 1856 -- 1919 ) Protectionist 24 September 1903 27 April 1904 Ballaarat , Vic , 1901 -- 1913 ( retired ) 1903 1st Deakin Chris Watson ( 1867 -- 1941 ) Labour 27 April 1904 18 August 1904 Bland , NSW , 1901 -- 1906 South Sydney , NSW , 1906 -- 1910 ( retired ) -- Watson George Reid ( 1845 -- 1918 ) Free Trade 18 August 1904 5 July 1905 East Sydney , NSW , 1901 -- 1909 ( resigned ) -- Reid ( 2 ) Alfred Deakin ( 1856 -- 1919 ) Protectionist 5 July 1905 13 November 1908 Ballaarat , Vic , 1901 -- 1913 (

**E1 top 1** — [Prime Minister of Australia](https://en.wikipedia.org//w/index.php?title=Prime_Minister_of_Australia&oldid=838312646)

Only one Prime Minister who had left the Federal Parliament ever returned . Stanley Bruce was defeated in his own seat in 1929 while Prime Minister , but was re-elected to parliament in 1931 . Other Prime Ministers were elected to parliaments other than the Australian federal parliament : Sir George Reid was elected to the UK House of Commons ( after his term as High Commissioner to the UK ) ; and Frank Forde was re-elected to the Queensland Parliament ( after his term as High Commissioner to Canada , and a failed attempt to re-enter the Federal Parliament ) .

**E2 top 1** — [Prime Minister of Australia](https://en.wikipedia.org//w/index.php?title=Prime_Minister_of_Australia&oldid=838312646)

Federation occurred on 1 January 1901 , but elections for the first parliament were not scheduled until late March . In the interim , an unelected caretaker government was necessary . In what is now known as the Hopetoun Blunder , the governor - general , Lord Hopetoun , invited Sir William Lyne , the premier of the most populous state , New South Wales , to form a government . Lyne was unable to do so and returned his commission in favour of Edmund Barton , who became the first Prime Minister and led the inaugural government into and beyond the election . During the second parliament , three parties ( Free Trade , Protectionist and Labor ) had roughly equal representation in the House of Representatives . The leaders of the three parties , Alfred Deakin , George Reid and Chris Watson each served as Prime Minister before losing a vote of confidence . As a result of

**E4 top 1** — [Prime Minister of Australia](https://en.wikipedia.org//w/index.php?title=Prime_Minister_of_Australia&oldid=838312646)

Federation occurred on 1 January 1901 , but elections for the first parliament were not scheduled until late March . In the interim , an unelected caretaker government was necessary . In what is now known as the Hopetoun Blunder , the governor - general , Lord Hopetoun , invited Sir William Lyne , the premier of the most populous state , New South Wales , to form a government . Lyne was unable to do so and returned his commission in favour of Edmund Barton , who became the first Prime Minister and led the inaugural government into and beyond the election . During the second parliament , three parties ( Free Trade , Protectionist and Labor ) had roughly equal representation in the House of Representatives . The leaders of the three parties , Alfred Deakin , George Reid and Chris Watson each served as Prime Minister before losing a vote of confidence . As a result of

**E6 top 1** — [Prime Minister of Australia](https://en.wikipedia.org//w/index.php?title=Prime_Minister_of_Australia&oldid=838312646)

Federation occurred on 1 January 1901 , but elections for the first parliament were not scheduled until late March . In the interim , an unelected caretaker government was necessary . In what is now known as the Hopetoun Blunder , the governor - general , Lord Hopetoun , invited Sir William Lyne , the premier of the most populous state , New South Wales , to form a government . Lyne was unable to do so and returned his commission in favour of Edmund Barton , who became the first Prime Minister and led the inaugural government into and beyond the election . During the second parliament , three parties ( Free Trade , Protectionist and Labor ) had roughly equal representation in the House of Representatives . The leaders of the three parties , Alfred Deakin , George Reid and Chris Watson each served as Prime Minister before losing a vote of confidence . As a result of



## 13 when did the philadelphia eagles play in the super bowl last

Query ID: `-2388570044858923128` · Nhóm: fine_tuning_degraded

Hạng positive: E1=14, E2=21, E3=46, E4=101, E5=44, E6=44

Qrel là câu ngắn trong Super Bowl XXXIX nói hai đội tái đấu tại Super Bowl LII sau mùa 2017. Hard chuyển trọng tâm sang bài Philadelphia Eagles và phần diễn biến mùa giải, làm qrel từ hạng 21 rơi ngoài top 100. RRF chỉ tìm lại ở hạng 44, ngoài cửa sổ re-ranking. Từ last còn phụ thuộc thời điểm snapshot; đây không phải đánh giá lịch thể thao hiện tại.

**Positive mẫu** — [Super Bowl XXXIX](https://en.wikipedia.org//w/index.php?title=Super_Bowl_XXXIX&oldid=837644458)

The Eagles and the Patriots met again in Super Bowl LII , following the 2017 season , with the Eagles taking their revenge 41 -- 33 .

**E1 top 1** — [Philadelphia Eagles](https://en.wikipedia.org//w/index.php?title=Philadelphia_Eagles&oldid=837324291)

The Philadelphia Eagles are a professional American football franchise based in Philadelphia , Pennsylvania . The Eagles compete in the National Football League ( NFL ) as a member club of the league 's National Football Conference ( NFC ) East division . They are Super Bowl champions , having won Super Bowl LII , their fourth NFL title , after winning in 1948 , 1949 , and 1960 .

**E2 top 1** — [Super Bowl XXXIX](https://en.wikipedia.org//w/index.php?title=Super_Bowl_XXXIX&oldid=837644458)

For the Eagles , with the loss , the city of Philadelphia would not see its first championship since the 76ers swept the 1983 NBA Finals until the next time their city 's teams played for a championship , when the Phillies won the 2008 World Series . The Eagles did not return to the Super Bowl until 2017 , also with a 13 - 3 record , and defeating the Falcons and Vikings in the playoffs .

**E4 top 1** — [Philadelphia Eagles](https://en.wikipedia.org//w/index.php?title=Philadelphia_Eagles&oldid=837324291)

The Eagles headed into their bye week with the best record in the NFL ( 8 -- 1 ) , and with Wentz leading the NFL MVP discussion with an NFL - leading 23 touchdowns to 5 interceptions . During their bye , the Eagles signed former Giants offensive tackle Will Beatty and former Saints linebacker Dannell Ellerbe to not only add depth but also players with Super Bowl experiences . Coming off of the bye week , the Philadelphia Eagles entered a Sunday night showdown with the defending NFC East champion Dallas Cowboys . The Eagles came out sluggish and trailed 9 -- 7 at the half . The team exploded in the second half though , rattling off 30 unanswered points to soundly defeat their rival by a final score of 37 -- 9 . The Eagles were rolling on a nine - game winning streak after a huge blowout win over the Chicago Bears . The Eagles

**E6 top 1** — [Super Bowl XXXIX](https://en.wikipedia.org//w/index.php?title=Super_Bowl_XXXIX&oldid=837644458)

Super Bowl XXXIX was an American football game played between the American Football Conference ( AFC ) champion New England Patriots and the National Football Conference ( NFC ) champion Philadelphia Eagles to decide the National Football League ( NFL ) champion for the 2004 season . The Patriots defeated the Eagles by the score of 24 -- 21 . The game was played on February 6 , 2005 , at Alltel Stadium in Jacksonville , Florida , the first time the Super Bowl was played in that city .



## 14 when's the last time the philadelphia eagles played the new england patriots

Query ID: `507570588061075741` · Nhóm: fine_tuning_degraded

Hạng positive: E1=53, E2=14, E3=27, E4=89, E5=32, E6=32

E2 top 1 mô tả diễn biến Eagles–Patriots dưới thời Foles, có thể chứa bằng chứng thay thế cho câu hỏi, còn qrel là câu tái đấu ở bài khác. Hard ưu tiên bảng thông tin đội và làm qrel từ hạng 14 xuống 89. Sau RRF qrel ở 32, chỉ ngoài ngưỡng top 30 hai vị trí nên E6 giữ nguyên hạng. Đây vừa là lỗi định vị đoạn vừa cho thấy giới hạn của nhãn và cutoff.

**Positive mẫu** — [Super Bowl XXXIX](https://en.wikipedia.org//w/index.php?title=Super_Bowl_XXXIX&oldid=837644458)

The Eagles and the Patriots met again in Super Bowl LII , following the 2017 season , with the Eagles taking their revenge 41 -- 33 .

**E1 top 1** — [Super Bowl XXXIX](https://en.wikipedia.org//w/index.php?title=Super_Bowl_XXXIX&oldid=837644458)

Super Bowl XXXIX was an American football game played between the American Football Conference ( AFC ) champion New England Patriots and the National Football Conference ( NFC ) champion Philadelphia Eagles to decide the National Football League ( NFL ) champion for the 2004 season . The Patriots defeated the Eagles by the score of 24 -- 21 . The game was played on February 6 , 2005 , at Alltel Stadium in Jacksonville , Florida , the first time the Super Bowl was played in that city .

**E2 top 1** — [Philadelphia Eagles](https://en.wikipedia.org//w/index.php?title=Philadelphia_Eagles&oldid=837324291)

With Foles at the helm , the Eagles started off the game strong , leading the Patriots 22 -- 12 at halftime . In the second half the Patriots gained momentum and for the first time took the lead in the 4th quarter 33 -- 32 . The Eagles rallied back and scored an 11 - yard Touchdown to tight end Zach Ertz . Later the Eagles converted on a 46 - yard field goal by Jake Elliott to lead 41 -- 33 . On the final play of the game with 9 seconds left , Brady threw a hail - mary pass directed toward tight end Rob Gronkowski which was bobbled by Patrick Robinson before being dropped in the end - zone as time expired , securing the win for the Eagles 41 -- 33 , and ending the 58 - year long championship drought . This would be Philadelphia 's first Super Bowl win and their fourth league

**E4 top 1** — [Philadelphia Eagles](https://en.wikipedia.org//w/index.php?title=Philadelphia_Eagles&oldid=837324291)

25 ) NFL : 1947 , 1948 , 1949 , 1960 , 1978 , 1979 , 1980 , 1981 , 1988 , 1989 , 1990 , 1992 , 1995 , 1996 , 2000 , 2001 , 2002 , 2003 , 2004 , 2006 , 2008 , 2009 , 2010 , 2013 , 2017 Home fields Baker Bowl ( 1933 -- 1935 ) Philadelphia Municipal Stadium ( 1936 -- 1939 , 1941 ) Connie Mack Stadium ( 1940 , 1942 -- 1957 ) Franklin Field ( 1958 -- 1970 ) Veterans Stadium ( 1971 -- 2002 ) Lincoln Financial Field ( 2003 -- present )

**E6 top 1** — [Super Bowl XXXIX](https://en.wikipedia.org//w/index.php?title=Super_Bowl_XXXIX&oldid=837644458)

Super Bowl XXXIX was an American football game played between the American Football Conference ( AFC ) champion New England Patriots and the National Football Conference ( NFC ) champion Philadelphia Eagles to decide the National Football League ( NFL ) champion for the 2004 season . The Patriots defeated the Eagles by the score of 24 -- 21 . The game was played on February 6 , 2005 , at Alltel Stadium in Jacksonville , Florida , the first time the Super Bowl was played in that city .



## 15 an american colonist who did not support the fight for independence

Query ID: `-2757133660923252051` · Nhóm: fine_tuning_degraded

Hạng positive: E1=101, E2=14, E3=22, E4=55, E5=101, E6=101

Đáp án theo qrel là định nghĩa Loyalists, đối lập với Patriots. Hard tìm đúng bài Loyalist nhưng ưu tiên danh sách tên từng người thay cho đoạn định nghĩa, làm qrel từ hạng 14 xuống 55. RRF loại qrel khỏi top 100 và E6 không cứu được. Truy xuất đúng tiêu đề chưa đủ khi query yêu cầu một khái niệm và quan hệ không ủng hộ độc lập.

**Positive mẫu** — [Loyalist (American Revolution)](https://en.wikipedia.org//w/index.php?title=Loyalist_(American_Revolution)&oldid=838344662)

Loyalists were American colonists who remained loyal to the British Crown during the American Revolutionary War . At the time they were often called Tories , Royalists , or King 's Men . They were opposed by the Patriots , those who supported the revolution and called them `` persons inimical to the liberties of America '' . Prominent Loyalists repeatedly assured the British government that many thousands of loyalists would spring to arms and fight for the crown . The British government acted in expectation of that , especially in the southern campaigns in 1780 - 81 . In practice , the number of loyalists in military service was far lower than expected . Across the colonies , Patriots watched suspected Loyalists very closely , and would not tolerate any organized Loyalist opposition . Many outspoken or militarily active loyalists were forced to flee , especially to their stronghold of New York City . William Franklin , the royal

**E1 top 1** — [United States Declaration of Independence](https://en.wikipedia.org//w/index.php?title=United_States_Declaration_of_Independence&oldid=807626071)

Some colonists still held out hope for reconciliation , but developments in early 1776 further strengthened public support for independence . In February 1776 , colonists learned of Parliament 's passage of the Prohibitory Act , which established a blockade of American ports and declared American ships to be enemy vessels . John Adams , a strong supporter of independence , believed that Parliament had effectively declared American independence before Congress had been able to . Adams labeled the Prohibitory Act the `` Act of Independency '' , calling it `` a compleat Dismemberment of the British Empire '' . Support for declaring independence grew even more when it was confirmed that King George had hired German mercenaries to use against his American subjects .

**E2 top 1** — [United States](https://en.wikipedia.org//w/index.php?title=United_States&oldid=807793349)

The American Revolutionary War was the first successful colonial war of independence against a European power . Americans had developed an ideology of `` republicanism '' asserting that government rested on the will of the people as expressed in their local legislatures . They demanded their rights as Englishmen and `` no taxation without representation '' . The British insisted on administering the empire through Parliament , and the conflict escalated into war .

**E4 top 1** — [Loyalist (American Revolution)](https://en.wikipedia.org//w/index.php?title=Loyalist_(American_Revolution)&oldid=838344662)

c. 1738 -- March 29 , 1827 ) , Staten Island resident who commanded a Tory detachment Sampson Salter Blowers ( March 10 , 1742 -- October 25 , 1842 ) , Boston , MA attorney Amos Botsford ( 1744 - 1812 ) , Yale College graduate and judge Jonathan Boucher ( 1738 -- 1804 ) Church of England priest in Maryland and Virginia and tutor to John Parke Custis , the stepson of George Washington William Augustus Bowles ( 1763 -- 1805 ) , also known as Estajoca , served with the Maryland Loyalist Battalion and was a Maryland - born English adventurer and organizer of Native American attempts to create their own state outside of Euro - American control . Joseph Brant Thayendenegea ( 1743 -- 1807 ) , Mohawk war leader Molly Brant ( c. 1736 -- 1796 ) , also known as Mary Brant , Konwatsi'tsiaienni , and Degonwadonti , was an influential Mohawk leader and

**E6 top 1** — [United States Declaration of Independence](https://en.wikipedia.org//w/index.php?title=United_States_Declaration_of_Independence&oldid=807626071)

The resolution passed unanimously , and was even supported by Pennsylvania 's John Dickinson , the leader of the anti-independence faction in Congress , who believed that it did not apply to his colony .



## 16 who warned europe to stay out of the americas

Query ID: `6166989945125161991` · Nhóm: fine_tuning_degraded

Hạng positive: E1=101, E2=67, E3=62, E4=84, E5=101, E6=101

BM25 top 1 là Honda Fit vì có Europe và Americas, hoàn toàn lệch chủ đề. Dense tìm đúng vùng nội dung Monroe Doctrine/Roosevelt Corollary nhưng ưu tiên đoạn bình luận, trong khi qrel là đoạn mở đầu. Hard làm hạng qrel từ 67 xuống 84. Câu hỏi thiếu ngữ cảnh thời điểm và liên quan hai học thuyết; không được suy ra một đáp án duy nhất chỉ từ tiêu đề đoạn có nhãn.

**Positive mẫu** — [Roosevelt Corollary](https://en.wikipedia.org//w/index.php?title=Roosevelt_Corollary&oldid=815269793)

The Roosevelt Corollary was an addition to the Monroe Doctrine articulated by President Theodore Roosevelt in his State of the Union address in 1904 after the Venezuela Crisis of 1902 -- 03 . The corollary states that the United States will intervene in conflicts between European countries and Latin American countries to enforce legitimate claims of the European powers , rather than having the Europeans press their claims directly .

**E1 top 1** — [Honda Fit](https://en.wikipedia.org//w/index.php?title=Honda_Fit&oldid=835979580)

Honda uses the nameplate `` Jazz '' in Europe , Oceania , the Middle East , Africa , and most parts of Asia -- and the name `` Fit '' in Japan , Sri Lanka , China , Taiwan , and the Americas .

**E2 top 1** — [Roosevelt Corollary](https://en.wikipedia.org//w/index.php?title=Roosevelt_Corollary&oldid=815269793)

( Roosevelt ) essentially turns the Monroe Doctrine on its head and toes says the Europeans should stay out , but the United States has the right , under the doctrine , to go in to exercise police power to keep the Europeans out of the way .

**E4 top 1** — [Roosevelt Corollary](https://en.wikipedia.org//w/index.php?title=Roosevelt_Corollary&oldid=815269793)

( Roosevelt ) essentially turns the Monroe Doctrine on its head and toes says the Europeans should stay out , but the United States has the right , under the doctrine , to go in to exercise police power to keep the Europeans out of the way .

**E6 top 1** — [Roosevelt Corollary](https://en.wikipedia.org//w/index.php?title=Roosevelt_Corollary&oldid=815269793)

The Roosevelt Corollary was an addition to the Monroe Doctrine ; however , it could be seen as a departure . While the Monroe Doctrine said European countries should stay out of Latin America , the Roosevelt Corollary took this further to say he had the right to exercise military force in Latin American countries to keep European countries out . Historian Walter LaFeber wrote



## 17 what's the dog's name on tom and jerry

Query ID: `-8463303168185775472` · Nhóm: reranking_changed

Hạng positive: E1=59, E2=29, E3=29, E4=44, E5=49, E6=49

Trong danh sách nhân vật có nhiều chó: Spike, chó nhỏ không tên và St. Bernard. Qrel mô tả Spike; E4 ưu tiên chó nhỏ không tên giống Spike, còn E6 ưu tiên St. Bernard. Fusion đặt qrel ở 49 nên re-ranking top 30 chỉ đổi các kết quả sai phía trên, không đổi hạng qrel. Việc top 10 thay đổi không đồng nghĩa chất lượng hoặc MRR được cải thiện.

**Positive mẫu** — [List of Tom and Jerry characters](https://en.wikipedia.org//w/index.php?title=List_of_Tom_and_Jerry_characters&oldid=812821786)

Spike , occasionally referred to as Butch or Killer , is a stern but occasionally dumb American bulldog who is particularly disapproving of cats , but a softie when it comes to mice ( though in his debut appearance , Dog Trouble , Spike goes after both Tom and Jerry ) , and later , his son Tyke . In the shorts Jerry would often try to get Tom in trouble with Spike making him a shoo - in for a beating from the bulldog . Spike has a few weaknesses that Tom tries to capitalize upon : his possessiveness about his bone and his ticklishness . He made his first appearance in the 1942 Tom and Jerry cartoon Dog Trouble , and his first speaking role was in 1944 's The Bodyguard , where he was voiced by Billy Bletcher up until 1949 , from which point he was voiced by Daws Butler . Unlike his father Spike ,

**E1 top 1** — [List of Tom and Jerry characters](https://en.wikipedia.org//w/index.php?title=List_of_Tom_and_Jerry_characters&oldid=812821786)

Though the character was created under the name Tuffy for the comics in 1942 , his early animated appearances ( from 1945 ) gave him the name Nibbles . From the 1950s , the mouse was called Tuffy on - screen as well . In Tom and Jerry : The Magic Ring , the name Nibbles was used again -- and the character was depicted as a pet - store mouse whom Jerry does n't know .

**E2 top 1** — [List of Tom and Jerry characters](https://en.wikipedia.org//w/index.php?title=List_of_Tom_and_Jerry_characters&oldid=812821786)

He is a mad scientist reminiscent of Frankenstein . He first appeared in Switchin ' Kitten and subsequently was the subject of a number of television episodes ( for e.g. ' Trojan Dog ' in Tom and Jerry Comedy Show ) and movies thereafter . In his first appearance , the mad scientist is the owner of Jerry ( who is also his assistant ) and has numerous cats trapped in a prison . When Jerry picks an orange cat named Lightning , the other cats flee in terror as the scientist pulls him out for his latest experiment . He switches the mind of the orange cat with that of a bulldog and presents him as his present to Jerry .

**E4 top 1** — [List of Tom and Jerry characters](https://en.wikipedia.org//w/index.php?title=List_of_Tom_and_Jerry_characters&oldid=812821786)

This nameless mouse - sized bulldog , designed similarly to Spike the Bulldog , is Jerry 's pet dog companion in only two shorts : The Cat 's Me - Ouch and Purr - Chance to Dream . His role is similar to Spike in cartoons such as The Bodyguard , Fit To Be Tied , and Much Ado About Mousing , which is to defend Jerry against Tom . He is presumably the oldest son of Spike before Tyke , and this could be identified by his looks and personality that is similar to his father Spike . Unlike Spike and Tyke he has a big bite ( similar to those of Looney Tunes ' Tasmanian Devil ) .

**E6 top 1** — [List of Tom and Jerry characters](https://en.wikipedia.org//w/index.php?title=List_of_Tom_and_Jerry_characters&oldid=812821786)

The St. Bernard is a dog who first appeared in Puttin ' on the Dog and then again in The A-Tom - Inable Snowman . Unlike other dogs in the series , he is not hostile to cats and even attends Tom medically .



## 18 who played daisy duke in the new dukes of hazzard

Query ID: `5350383719875421584` · Nhóm: reranking_changed

Hạng positive: E1=14, E2=33, E3=32, E4=48, E5=24, E6=5

Dense ưu tiên bảng cast của series gốc với Catherine Bach, còn câu hỏi hướng đến bản phim mới. E6 top 1 là cast phim có Jessica Simpson đóng Daisy Duke, trong khi positive được gán ở đoạn tóm tắt cốt truyện cũng ghi Jessica Simpson. Vì nhãn thiếu, đoạn cast có đáp án không được tính positive; qrel vẫn ở hạng 5 dù re-ranking đã chọn bằng chứng ngữ nghĩa rất rõ.

**Positive mẫu** — [The Dukes of Hazzard (film)](https://en.wikipedia.org//w/index.php?title=The_Dukes_of_Hazzard_(film)&oldid=838270535)

Cousins Bo ( Seann William Scott ) , Luke ( Johnny Knoxville ) , and Daisy Duke ( Jessica Simpson ) run a moonshine business for their Uncle Jesse ( Willie Nelson ) in Hazzard County , Georgia . The cousins ' primary mode of transportation is an orange 1969 Dodge Charger that the boys affectionately refer to as the `` General Lee '' . Along the way , the family is tormented by corrupt Hazzard County Commissioner Jefferson Davis Hogg , widely known as `` Boss Hogg '' ( Burt Reynolds ) , and his willing but dimwitted henchman , Sheriff Rosco P. Coltrane ( M.C. Gainey ) .

**E1 top 1** — [The Dukes of Hazzard (film)](https://en.wikipedia.org//w/index.php?title=The_Dukes_of_Hazzard_(film)&oldid=838270535)

Some have countered that the original series also contained sexual themes , primarily Catherine Bach 's ( Daisy Duke ) much - displayed `` short shorts '' ( which have become so ubiquitous in American culture that skimpy blue jean cutoff shorts are now often simply called `` Daisy Dukes '' ) . In a film review , a New York Daily News entertainment columnist said the movie 's sex humor is `` cruder '' than the TV series , but that it is `` nearly identical to the TV series in ... its ogling of the posterior of cousin Daisy Duke . ''

**E2 top 1** — [The Dukes of Hazzard](https://en.wikipedia.org//w/index.php?title=The_Dukes_of_Hazzard&oldid=846168304)

Character Portrayed by Season Reunion ! Hazzard in Hollywood 5 6 7 Luke Duke Tom Wopat Main Recurring Main Bo Duke John Schneider Main Recurring Main Daisy Duke Catherine Bach Main Jesse Duke Denver Pyle Main Sheriff Rosco P. Coltrane James Best Main Boss Hogg Sorrell Booke Main Cooter Davenport Ben Jones Main Deputy Enos Strate Sonny Shroyer Main Recurring Main Deputy Cletus Hogg Rick Hurst Recurring Main Guest Main Coy Duke Byron Cherry Main Vance Duke Christopher Mayer Main The Balladeer Waylon Jennings Main

**E4 top 1** — [The Dukes of Hazzard](https://en.wikipedia.org//w/index.php?title=The_Dukes_of_Hazzard&oldid=846168304)

Character Portrayed by Season Reunion ! Hazzard in Hollywood 5 6 7 Luke Duke Tom Wopat Main Recurring Main Bo Duke John Schneider Main Recurring Main Daisy Duke Catherine Bach Main Jesse Duke Denver Pyle Main Sheriff Rosco P. Coltrane James Best Main Boss Hogg Sorrell Booke Main Cooter Davenport Ben Jones Main Deputy Enos Strate Sonny Shroyer Main Recurring Main Deputy Cletus Hogg Rick Hurst Recurring Main Guest Main Coy Duke Byron Cherry Main Vance Duke Christopher Mayer Main The Balladeer Waylon Jennings Main

**E6 top 1** — [The Dukes of Hazzard (film)](https://en.wikipedia.org//w/index.php?title=The_Dukes_of_Hazzard_(film)&oldid=838270535)

Johnny Knoxville as Luke Duke Seann William Scott as Bo Duke Jessica Simpson as Daisy Duke Burt Reynolds as Boss Hogg Willie Nelson as Uncle Jesse Duke David Koechner as Cooter Davenport M.C. Gainey as Sheriff Rosco P. Coltrane Michael Weston as Deputy Enos Strate Lynda Carter as Pauline James Roday as Billy Prickett Kevin Heffernan as Derek `` Sheev '' Sheevington Nikki Griffin as Katie - Lynn Johnson Jacqui Maxwell as Annette Alice Greczyn as Laurie Pullman Junior Brown as The Balladeer ( narrator ) Joe Don Baker as Governor Jim Applewhite Barry Corbin as Bill Pullman Andrew Prine as Angry Man Randy Orton as Bo Duke ( Stunt double )



## 19 who turned out to be the mother on how i met your mother

Query ID: `-4316845615436935736` · Nhóm: reranking_changed

Hạng positive: E1=5, E2=90, E3=58, E4=101, E5=26, E6=1

Hard top 1 là lịch sử sản xuất của series, bỏ lỡ chunk giới thiệu nhân vật ngoài top 100. BM25 bổ sung positive nên RRF giữ được ở hạng 26. Cross-Encoder nâng lên top 1 đoạn nêu Tracy McConnell là The Mother. Đây là minh họa rõ cho việc một nhánh bổ sung ứng viên đúng và re-ranking cải thiện thứ tự khi positive nằm trong cửa sổ 30.

**Positive mẫu** — [The Mother (How I Met Your Mother)](https://en.wikipedia.org//w/index.php?title=The_Mother_(How_I_Met_Your_Mother)&oldid=802354471)

Tracy McConnell , better known as `` The Mother '' , is the title character from the CBS television sitcom How I Met Your Mother . The show , narrated by Future Ted , tells the story of how Ted Mosby met The Mother . Tracy McConnell appears in 8 episodes from `` Lucky Penny '' to `` The Time Travelers '' as an unseen character ; she was first seen fully in `` Something New '' and was promoted to a main character in season 9 . The Mother is played by Cristin Milioti .

**E1 top 1** — [How I Met Your Mother](https://en.wikipedia.org//w/index.php?title=How_I_Met_Your_Mother&oldid=807766714)

13 , 2014 October 22 , 2014 208 Includes : All Out of Spoilers : Looking Back at Your Mother -- A Retrospective Table Read of the Series Finale with the Entire Cast The Secret of the Pineapple Incident Revealed Meeting the Mother How I Met Your Mother at Comic - Con 2013 - 2014 The Mosby Kids : 8 Years on the Couch How We Filmed the Kids Plus All the Special Features from Every Previous Season

**E2 top 1** — [The Mother (How I Met Your Mother)](https://en.wikipedia.org//w/index.php?title=The_Mother_(How_I_Met_Your_Mother)&oldid=802354471)

The Mother is first shown meeting Louis in `` How Your Mother Met Me '' as she is left to carry the band equipment while the now - lead band member Darren talks to his fans . Later at MacLaren 's Pub , she tells him she 's not yet ready to date . Louis asks her to give him a call if she changes her mind and they begin dating not long after .

**E4 top 1** — [How I Met Your Mother](https://en.wikipedia.org//w/index.php?title=How_I_Met_Your_Mother&oldid=815781413)

How I Met Your Mother was inspired by Carter Bays and Craig Thomas 's idea to `` write about our friends and the stupid stuff we did in New York '' , where they previously worked as writers for Late Show with David Letterman , among others . The two drew from their friendship in creating the characters . Ted is based loosely on Bays , and Marshall and Lily are based loosely on Thomas and his wife . Thomas ' wife Rebecca was initially reluctant to have a character based on her but agreed if they could get Alyson Hannigan to play her . Hannigan was looking to do more comedy work and was available . Josh Radnor and Jason Segel , who were cast as Ted and Marshall , respectively , were not well known , though Segel had been a cast member on the short - lived Freaks and Geeks and a recurring guest star on Judd

**E6 top 1** — [The Mother (How I Met Your Mother)](https://en.wikipedia.org//w/index.php?title=The_Mother_(How_I_Met_Your_Mother)&oldid=802354471)

Tracy McConnell , better known as `` The Mother '' , is the title character from the CBS television sitcom How I Met Your Mother . The show , narrated by Future Ted , tells the story of how Ted Mosby met The Mother . Tracy McConnell appears in 8 episodes from `` Lucky Penny '' to `` The Time Travelers '' as an unseen character ; she was first seen fully in `` Something New '' and was promoted to a main character in season 9 . The Mother is played by Cristin Milioti .



## 20 what is the first step in the evolution of the eye

Query ID: `6556718257422998662` · Nhóm: reranking_changed

Hạng positive: E1=40, E2=32, E3=29, E4=21, E5=31, E6=31

Positive mô tả photoreceptor proteins và eyespots, tức giai đoạn chức năng ban đầu. Top 1 Dense nói về diễn giải của Darwin, còn E6 ưu tiên hóa thạch mắt đầu tiên, một nghĩa khác của first. E4 đã có qrel hạng 21 nhưng RRF đẩy xuống 31, vừa ngoài top 30 nên E6 không đổi được hạng. Mở rộng candidate depth là giả thuyết nghiên cứu tiếp theo, phải lựa chọn bằng validation trong run mới.

**Positive mẫu** — [Evolution of the eye](https://en.wikipedia.org//w/index.php?title=Evolution_of_the_eye&oldid=838517245)

The earliest predecessors of the eye were photoreceptor proteins that sense light , found even in unicellular organisms , called `` eyespots '' . Eyespots can only sense ambient brightness : they can distinguish light from dark , sufficient for photoperiodism and daily synchronization of circadian rhythms . They are insufficient for vision , as they can not distinguish shapes or determine the direction light is coming from . Eyespots are found in nearly all major animal groups , and are common among unicellular organisms , including euglena . The euglena 's eyespot , called a stigma , is located at its anterior end . It is a small splotch of red pigment which shades a collection of light sensitive crystals . Together with the leading flagellum , the eyespot allows the organism to move in response to light , often toward the light to assist in photosynthesis , and to predict day and night , the primary function of

**E1 top 1** — [Evolution of the eye](https://en.wikipedia.org//w/index.php?title=Evolution_of_the_eye&oldid=838517245)

In 1802 , philosopher William Paley called it a miracle of `` design '' . Charles Darwin himself wrote in his Origin of Species , that the evolution of the eye by natural selection seemed at first glance `` absurd in the highest possible degree '' . However , he went on that despite the difficulty in imagining it , its evolution was perfectly feasible :

**E2 top 1** — [Evolution of the eye](https://en.wikipedia.org//w/index.php?title=Evolution_of_the_eye&oldid=838517245)

He suggested a stepwise evolution from `` an optic nerve merely coated with pigment , and without any other mechanism '' to `` a moderately high stage of perfection '' , and gave examples of existing intermediate steps . Darwin 's suggestions were soon shown to be correct , and current research is investigating the genetic mechanisms underlying eye development and evolution .

**E4 top 1** — [Evolution of the eye](https://en.wikipedia.org//w/index.php?title=Evolution_of_the_eye&oldid=838517245)

He suggested a stepwise evolution from `` an optic nerve merely coated with pigment , and without any other mechanism '' to `` a moderately high stage of perfection '' , and gave examples of existing intermediate steps . Darwin 's suggestions were soon shown to be correct , and current research is investigating the genetic mechanisms underlying eye development and evolution .

**E6 top 1** — [Evolution of the eye](https://en.wikipedia.org//w/index.php?title=Evolution_of_the_eye&oldid=838517245)

The first fossils of eyes found to date are from the lower Cambrian period ( about 540 million years ago ) . The lower Cambrian had a burst of apparently rapid evolution , called the `` Cambrian explosion '' . One of the many hypotheses for `` causes '' of the Cambrian explosion is the `` Light Switch '' theory of Andrew Parker : It holds that the evolution of eyes started an arms race that accelerated evolution . Before the Cambrian explosion , animals may have sensed light , but did not use it for fast locomotion or navigation by vision .

