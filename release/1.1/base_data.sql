--
-- PostgreSQL database dump
--

-- Dumped from database version 12.22 (Ubuntu 12.22-0ubuntu0.20.04.4)
-- Dumped by pg_dump version 12.22 (Ubuntu 12.22-0ubuntu0.20.04.4)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Data for Name: user; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public."user" (id, password, last_login, username, email, create_time, admin_type, reset_password_token, reset_password_token_expire_time, auth_token, two_factor_auth, tfa_token, open_api, open_api_appkey, is_disabled, problem_permission, session_keys) FROM stdin;
16	pbkdf2_sha256$260000$ZrRw7KxNSHcY0xD1zaQXhP$lnUns+xR3TVw/8Hi1EqoIVdAiM5xrToZtHW5S0JO2nE=	\N	1aaaaaa	\N	2026-11-29 20:16:57.942996+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	[]
8	pbkdf2_sha256$260000$ZyPA3Hi7zI6BEK0omPTTNK$loMg0mXxsUESRMM8uzWwAHQ82wSCDh6kXAA80cIEcHE=	2026-12-01 20:54:48.574393+08	demo_student	\N	2026-11-29 14:26:30.11385+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	["gtkjmku8bmt8e50kr3ioct6uei78eo56", "k3nuz8neo3nl1oyt2us0wo7dyavkk7im", "sha7s0ftaqccm2dh8t7j8ngr1i0e9f9o", "v76yu4x85auqf2x6hns6k0uqqhaz5nem", "g0mx6veb24rfmcge83wk3lttnrco7iwt", "fnqnbhaou56luokd9mevz0ccge4enn4g", "t3ou8u9mk65l1tfvwng8akmv8p8kzxfg", "m7gizvoo7w62vcghfqgne1k1p3n5tnv0", "w415hyonjgs0dkvvwcoqm3wft5mkm5lx", "ixsyyqr78395wg3x5b8d7g9exf7xj0i7", "zza36ot8sh7og83rzt4i6i3sd6g0z5s7", "k1pkn7qmwgnra5u19ddbtrzjew172rjl", "2vf4r2d929hmqwjtkqr7ifsc8ywehnmn", "1cx8qlxnexo31q43yeic609b4vnk2ne0", "rw68w66oajqexkxnpnhy00zifcajyzez", "89vxg03r5vz9dqd8ives5bbqs8bnrs9w", "9k8pk1yu7jobdzw88z28zm2waz8t4ddo", "mdu2ae9t0n82l1csmoqjikr4c5momtjn", "39hpcyo4dlns6gcle3jk4lh0y02ushd7", "5mgtpf025re9ffl42irly41gp2rjl19l", "ebahjou7a9xjsytnb182r42b3f5tpw4n", "y0ccfdxomw1ovxe2okol9z6nebb10zob", "mwydtnyxwjhu2xmnhlwfv9u3458kmj9j", "svqcj6m3f75rmj0w6p5yw4x21ihx972t"]
10	pbkdf2_sha256$260000$ghPl6E24mlqGOfjrr2ydZu$wmTOdBWDrCypnd4NuAAcYR9SUWyAQPcaGIGQpzNTT8M=	2026-12-01 21:05:58.305479+08	student	111@qq.com	2026-11-29 20:08:57.166242+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	["w0f5v4ydey511gyt4lhtmq6wmyerjz46", "yko2waypq46ajo47lny3bn4nhnfwilua", "ykfbf5euz6cko94yuxg4mgmhsgb51s2n"]
3	pbkdf2_sha256$260000$TLLGy77i8O3jdwRuTP0rxc$CMaHPYMCT3O14EEIvUSehSPzi9WDTANsCztT5QOYmkI=	2026-11-29 17:53:27.880349+08	student0	student0@qq.com	2026-11-29 14:02:12.46531+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	["ilsjtmrkecca0so7mr4tv3fs8cpazkin", "t0v5aftniefzojabvvayj70p7fjbhve5", "355yf29a1tx5ae93o9witqsm1uyppkd6"]
25	pbkdf2_sha256$260000$heaiFO14o96xqenCMwCHQT$RvfDygidZ/YjDmq3szNSf1o5iL6W2WRrFiMnmS4Gkig=	2026-11-29 20:26:44.617907+08	asdas	\N	2026-11-29 20:26:12.576672+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	["bgy2whuua5wprr1ahg4joqnm5229rtse"]
13	pbkdf2_sha256$260000$FaTfvffgzlehWrCqY8qfKU$fVjiHbCe9SgaOeMGvHuFs6EhMXyv+69/L22b1tz6A2o=	\N	test0	\N	2026-11-29 20:16:18.110912+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	[]
27	pbkdf2_sha256$260000$uzXo3qch2qYK5TRD7uxgac$H/c8ixii99qhLih+1GU1/7vJ1duLefjpUBleq0xJGuk=	2026-12-01 21:10:16.162178+08	teacher1	984@qq.com	2026-12-01 21:08:04.984973+08	Admin	\N	\N	\N	f	\N	f	\N	f	None	["n715gy2gg6lwqtb6uj4q3bgm368l348r", "bf4a6bsm41blv27tjq4zda8g0glzpil2"]
14	pbkdf2_sha256$260000$sg0h0BJEv8KXeNTt3VJ9Ts$D0MArA5KIHwheXuUravDwN09nG8Y/MMBigkIOkyOA44=	\N	0test	\N	2026-11-29 20:16:27.646286+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	[]
21	pbkdf2_sha256$260000$f3BnkCNK9sQUD5IligdH7X$78akhVQ+KxKcY5iVqZ8PdXkRBiNzEY6B+Yte3peSD20=	\N	sdfs1	\N	2026-11-29 20:22:41.211219+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	[]
28	pbkdf2_sha256$260000$sUGLfs6rs3hpS32skPIWdK$gWnCiBpMt8RXqaGTQ5zQ5n+bO2A3FlZdx1jTRGncFrQ=	2026-12-01 21:09:06.093459+08	student2	4145@qq.com	2026-12-01 21:08:12.021348+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	["k5gmaj1bidtqedxn49yzrk6i6xftnkav"]
15	pbkdf2_sha256$260000$fc6wJ8uyxU0tEiZQHK2ErQ$Ex03Vgw5xG2BVtUu+1yQBoyNB8m5iHs2DFCVWKRzV1A=	\N	aaa1	\N	2026-11-29 20:16:51.519213+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	[]
30	pbkdf2_sha256$260000$Y0iEgerRx5Ueb5Q83hDgUF$0ZNAgggXCPUn109dRXQBvbnxaUMLiq3jMkUjBfEXVp0=	2026-12-08 10:54:39.264358+08	aa	65@qq.com	2026-12-03 16:18:07.136606+08	Regular User	\N	\N	\N	f	\N	f	\N	f	None	["87vn8yyqa9d9j4fj75iyt4gekk5rsz6k", "r875oq8okr5c8vvivcyqp097oz0cylms", "3gh6vcgii9jcyhyitpsdpjyw1ymkusp2", "k3sfmri0rt2r2zh4wickscxt8jqv6q9x", "7ehoqvid7dofpyg6gnqtmd2e6gpaylll", "2at1qpd099c51aml6c46s6rndt3ngtsd"]
26	pbkdf2_sha256$260000$DIARqPKQ2qQ2zBo1pTMK5e$LEX3+YCOGrSbHNsdZALjBtYv6wt4JZ0SfdLInetk6OI=	2026-12-08 11:36:48.27602+08	teacher	124534@qq.com	2026-12-01 20:59:08.067262+08	Admin	\N	\N	\N	f	\N	f	\N	f	None	["ekuaadl4i67c45bln6tpd1psyzbzxs43", "tehzm9lrcobuj4qah7lxmecs0zov9nts"]
1	pbkdf2_sha256$260000$TOPAXgi1nD92Qw0U57lnkg$z072Mu5fuaMF809ZgmrwFrzPPmEDM1nhp9h0p3ylHzw=	2026-12-08 11:37:29.226159+08	root	\N	2026-11-20 13:41:36.984844+08	Super Admin	\N	\N	\N	f	851bd218d01358c4487b403a30fcee96	f	\N	f	All	["0qn3w1knp2403szxabzjw38bnd1bjflo", "twq9ibyga0jfh9hokwazg8w11s0igmt0"]
\.


--
-- Data for Name: announcement; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.announcement (id, title, content, create_time, last_update_time, visible, created_by_id) FROM stdin;
\.


--
-- Data for Name: article_category; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.article_category (id, name, order_index, create_time) FROM stdin;
\.


--
-- Data for Name: auth_group; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_group (id, name) FROM stdin;
\.


--
-- Data for Name: django_content_type; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_content_type (id, app_label, model) FROM stdin;
1	auth	permission
2	auth	group
3	sessions	session
4	contenttypes	contenttype
5	django_dramatiq	task
6	account	user
7	account	userprofile
8	announcement	announcement
9	conf	judgeserver
10	problem	problem
11	problem	problemtag
12	contest	acmcontestrank
13	contest	contest
14	contest	contestannouncement
15	contest	oicontestrank
16	submission	submission
17	options	sysoptions
18	class_group	classexercise
19	class_group	classexerciseproblem
20	class_group	classmember
21	class_group	classinfo
22	class_group	classinvitation
23	class_group	classpaperquestion
24	class_group	classpapersubmission
25	class_group	classpaper
26	class_group	papercategory
27	class_group	classexercisepaper
28	solution	problemsolution
29	solution	solutioncomment
30	solution	solutionlike
31	class_group	classpackagesubmission
32	class_group	publicexercise
33	class_group	publicexerciseproblem
34	class_group	publicexercisesection
35	contest	contestpaper
36	class_group	braingamequestion
37	class_group	braingamescore
38	class_group	articlelike
39	class_group	article
40	class_group	articlefavorite
41	class_group	articlecomment
42	class_group	exampaper
43	class_group	exam
44	class_group	articlecategory
\.


--
-- Data for Name: auth_permission; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_permission (id, name, content_type_id, codename) FROM stdin;
1	Can add permission	1	add_permission
2	Can change permission	1	change_permission
3	Can delete permission	1	delete_permission
4	Can view permission	1	view_permission
5	Can add group	2	add_group
6	Can change group	2	change_group
7	Can delete group	2	delete_group
8	Can view group	2	view_group
9	Can add session	3	add_session
10	Can change session	3	change_session
11	Can delete session	3	delete_session
12	Can view session	3	view_session
13	Can add content type	4	add_contenttype
14	Can change content type	4	change_contenttype
15	Can delete content type	4	delete_contenttype
16	Can view content type	4	view_contenttype
17	Can add task	5	add_task
18	Can change task	5	change_task
19	Can delete task	5	delete_task
20	Can view task	5	view_task
21	Can add user	6	add_user
22	Can change user	6	change_user
23	Can delete user	6	delete_user
24	Can view user	6	view_user
25	Can add user profile	7	add_userprofile
26	Can change user profile	7	change_userprofile
27	Can delete user profile	7	delete_userprofile
28	Can view user profile	7	view_userprofile
29	Can add announcement	8	add_announcement
30	Can change announcement	8	change_announcement
31	Can delete announcement	8	delete_announcement
32	Can view announcement	8	view_announcement
33	Can add judge server	9	add_judgeserver
34	Can change judge server	9	change_judgeserver
35	Can delete judge server	9	delete_judgeserver
36	Can view judge server	9	view_judgeserver
37	Can add problem	10	add_problem
38	Can change problem	10	change_problem
39	Can delete problem	10	delete_problem
40	Can view problem	10	view_problem
41	Can add problem tag	11	add_problemtag
42	Can change problem tag	11	change_problemtag
43	Can delete problem tag	11	delete_problemtag
44	Can view problem tag	11	view_problemtag
45	Can add acm contest rank	12	add_acmcontestrank
46	Can change acm contest rank	12	change_acmcontestrank
47	Can delete acm contest rank	12	delete_acmcontestrank
48	Can view acm contest rank	12	view_acmcontestrank
49	Can add contest	13	add_contest
50	Can change contest	13	change_contest
51	Can delete contest	13	delete_contest
52	Can view contest	13	view_contest
53	Can add contest announcement	14	add_contestannouncement
54	Can change contest announcement	14	change_contestannouncement
55	Can delete contest announcement	14	delete_contestannouncement
56	Can view contest announcement	14	view_contestannouncement
57	Can add oi contest rank	15	add_oicontestrank
58	Can change oi contest rank	15	change_oicontestrank
59	Can delete oi contest rank	15	delete_oicontestrank
60	Can view oi contest rank	15	view_oicontestrank
61	Can add submission	16	add_submission
62	Can change submission	16	change_submission
63	Can delete submission	16	delete_submission
64	Can view submission	16	view_submission
65	Can add sys options	17	add_sysoptions
66	Can change sys options	17	change_sysoptions
67	Can delete sys options	17	delete_sysoptions
68	Can view sys options	17	view_sysoptions
69	Can add class exercise	18	add_classexercise
70	Can change class exercise	18	change_classexercise
71	Can delete class exercise	18	delete_classexercise
72	Can view class exercise	18	view_classexercise
73	Can add class exercise problem	19	add_classexerciseproblem
74	Can change class exercise problem	19	change_classexerciseproblem
75	Can delete class exercise problem	19	delete_classexerciseproblem
76	Can view class exercise problem	19	view_classexerciseproblem
77	Can add class member	20	add_classmember
78	Can change class member	20	change_classmember
79	Can delete class member	20	delete_classmember
80	Can view class member	20	view_classmember
81	Can add class info	21	add_classinfo
82	Can change class info	21	change_classinfo
83	Can delete class info	21	delete_classinfo
84	Can view class info	21	view_classinfo
85	Can add class invitation	22	add_classinvitation
86	Can change class invitation	22	change_classinvitation
87	Can delete class invitation	22	delete_classinvitation
88	Can view class invitation	22	view_classinvitation
89	Can add class paper question	23	add_classpaperquestion
90	Can change class paper question	23	change_classpaperquestion
91	Can delete class paper question	23	delete_classpaperquestion
92	Can view class paper question	23	view_classpaperquestion
93	Can add class paper submission	24	add_classpapersubmission
94	Can change class paper submission	24	change_classpapersubmission
95	Can delete class paper submission	24	delete_classpapersubmission
96	Can view class paper submission	24	view_classpapersubmission
97	Can add class paper	25	add_classpaper
98	Can change class paper	25	change_classpaper
99	Can delete class paper	25	delete_classpaper
100	Can view class paper	25	view_classpaper
101	Can add paper category	26	add_papercategory
102	Can change paper category	26	change_papercategory
103	Can delete paper category	26	delete_papercategory
104	Can view paper category	26	view_papercategory
105	Can add class exercise paper	27	add_classexercisepaper
106	Can change class exercise paper	27	change_classexercisepaper
107	Can delete class exercise paper	27	delete_classexercisepaper
108	Can view class exercise paper	27	view_classexercisepaper
109	Can add problem solution	28	add_problemsolution
110	Can change problem solution	28	change_problemsolution
111	Can delete problem solution	28	delete_problemsolution
112	Can view problem solution	28	view_problemsolution
113	Can add solution comment	29	add_solutioncomment
114	Can change solution comment	29	change_solutioncomment
115	Can delete solution comment	29	delete_solutioncomment
116	Can view solution comment	29	view_solutioncomment
117	Can add solution like	30	add_solutionlike
118	Can change solution like	30	change_solutionlike
119	Can delete solution like	30	delete_solutionlike
120	Can view solution like	30	view_solutionlike
121	Can add class package submission	31	add_classpackagesubmission
122	Can change class package submission	31	change_classpackagesubmission
123	Can delete class package submission	31	delete_classpackagesubmission
124	Can view class package submission	31	view_classpackagesubmission
125	Can add public exercise	32	add_publicexercise
126	Can change public exercise	32	change_publicexercise
127	Can delete public exercise	32	delete_publicexercise
128	Can view public exercise	32	view_publicexercise
129	Can add public exercise problem	33	add_publicexerciseproblem
130	Can change public exercise problem	33	change_publicexerciseproblem
131	Can delete public exercise problem	33	delete_publicexerciseproblem
132	Can view public exercise problem	33	view_publicexerciseproblem
133	Can add public exercise section	34	add_publicexercisesection
134	Can change public exercise section	34	change_publicexercisesection
135	Can delete public exercise section	34	delete_publicexercisesection
136	Can view public exercise section	34	view_publicexercisesection
137	Can add contest paper	35	add_contestpaper
138	Can change contest paper	35	change_contestpaper
139	Can delete contest paper	35	delete_contestpaper
140	Can view contest paper	35	view_contestpaper
141	Can add brain game question	36	add_braingamequestion
142	Can change brain game question	36	change_braingamequestion
143	Can delete brain game question	36	delete_braingamequestion
144	Can view brain game question	36	view_braingamequestion
145	Can add brain game score	37	add_braingamescore
146	Can change brain game score	37	change_braingamescore
147	Can delete brain game score	37	delete_braingamescore
148	Can view brain game score	37	view_braingamescore
149	Can add article like	38	add_articlelike
150	Can change article like	38	change_articlelike
151	Can delete article like	38	delete_articlelike
152	Can view article like	38	view_articlelike
153	Can add article	39	add_article
154	Can change article	39	change_article
155	Can delete article	39	delete_article
156	Can view article	39	view_article
157	Can add article favorite	40	add_articlefavorite
158	Can change article favorite	40	change_articlefavorite
159	Can delete article favorite	40	delete_articlefavorite
160	Can view article favorite	40	view_articlefavorite
161	Can add article comment	41	add_articlecomment
162	Can change article comment	41	change_articlecomment
163	Can delete article comment	41	delete_articlecomment
164	Can view article comment	41	view_articlecomment
165	Can add exam paper	42	add_exampaper
166	Can change exam paper	42	change_exampaper
167	Can delete exam paper	42	delete_exampaper
168	Can view exam paper	42	view_exampaper
169	Can add exam	43	add_exam
170	Can change exam	43	change_exam
171	Can delete exam	43	delete_exam
172	Can view exam	43	view_exam
173	Can add article category	44	add_articlecategory
174	Can change article category	44	change_articlecategory
175	Can delete article category	44	delete_articlecategory
176	Can view article category	44	view_articlecategory
\.


--
-- Data for Name: auth_group_permissions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.auth_group_permissions (id, group_id, permission_id) FROM stdin;
\.


--
-- Data for Name: django_migrations; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.django_migrations (id, app, name, applied) FROM stdin;
1	account	0001_initial	2026-11-20 13:41:35.0071+08
2	account	0002_auto_20170209_1028	2026-11-20 13:41:35.013468+08
3	account	0003_userprofile_total_score	2026-11-20 13:41:35.019658+08
4	account	0005_auto_20170830_1154	2026-11-20 13:41:35.033328+08
5	account	0006_user_session_keys	2026-11-20 13:41:35.041581+08
6	account	0008_auto_20171011_1214	2026-11-20 13:41:35.154988+08
7	account	0009_auto_20171125_1514	2026-11-20 13:41:35.160624+08
8	account	0010_auto_20180501_0436	2026-11-20 13:41:35.19046+08
9	account	0011_auto_20180501_0456	2026-11-20 13:41:35.194073+08
10	account	0012_userprofile_language	2026-11-20 13:41:35.19728+08
11	announcement	0001_initial	2026-11-20 13:41:35.209543+08
12	announcement	0002_auto_20171011_1214	2026-11-20 13:41:35.214357+08
13	announcement	0003_auto_20180501_0436	2026-11-20 13:41:35.219348+08
14	contenttypes	0001_initial	2026-11-20 13:41:35.227314+08
15	contenttypes	0002_remove_content_type_name	2026-11-20 13:41:35.233856+08
16	auth	0001_initial	2026-11-20 13:41:35.266955+08
17	auth	0002_alter_permission_name_max_length	2026-11-20 13:41:35.27229+08
18	auth	0003_alter_user_email_max_length	2026-11-20 13:41:35.275989+08
19	auth	0004_alter_user_username_opts	2026-11-20 13:41:35.279445+08
20	auth	0005_alter_user_last_login_null	2026-11-20 13:41:35.283299+08
21	auth	0006_require_contenttypes_0002	2026-11-20 13:41:35.285074+08
22	auth	0007_alter_validators_add_error_messages	2026-11-20 13:41:35.288297+08
23	auth	0008_alter_user_username_max_length	2026-11-20 13:41:35.291789+08
24	auth	0009_alter_user_last_name_max_length	2026-11-20 13:41:35.29501+08
25	auth	0010_alter_group_name_max_length	2026-11-20 13:41:35.301187+08
26	auth	0011_update_proxy_permissions	2026-11-20 13:41:35.305599+08
27	auth	0012_alter_user_first_name_max_length	2026-11-20 13:41:35.311079+08
28	conf	0001_initial	2026-11-20 13:41:35.328544+08
29	conf	0002_auto_20171011_1214	2026-11-20 13:41:35.337782+08
30	conf	0003_judgeserver_is_disabled	2026-11-20 13:41:35.341083+08
31	conf	0004_auto_20180501_0436	2026-11-20 13:41:35.349036+08
32	problem	0001_initial	2026-11-20 13:41:35.381052+08
33	contest	0001_initial	2026-11-20 13:41:35.473351+08
34	contest	0002_auto_20170209_0845	2026-11-20 13:41:35.525533+08
35	contest	0003_auto_20170217_0820	2026-11-20 13:41:35.566728+08
36	contest	0004_auto_20170717_1324	2026-11-20 13:41:35.577528+08
37	contest	0005_auto_20170823_0918	2026-11-20 13:41:35.592806+08
38	contest	0006_auto_20171011_1214	2026-11-20 13:41:35.62448+08
39	contest	0007_contestannouncement_visible	2026-11-20 13:41:35.631021+08
40	contest	0008_contest_allowed_ip_ranges	2026-11-20 13:41:35.638996+08
41	contest	0009_auto_20180501_0436	2026-11-20 13:41:35.663683+08
42	contest	0010_auto_20190326_0201	2026-11-20 13:41:35.680704+08
43	django_dramatiq	0001_initial	2026-11-20 13:41:35.688635+08
44	django_dramatiq	0002_auto_20191104_1354	2026-11-20 13:41:35.699433+08
45	django_dramatiq	0003_auto_20200204_0842	2026-11-20 13:41:35.703213+08
46	options	0001_initial	2026-11-20 13:41:35.713619+08
47	options	0002_auto_20180501_0436	2026-11-20 13:41:35.717185+08
48	options	0003_migrate_languages_options	2026-11-20 13:41:35.72016+08
49	submission	0001_initial	2026-11-20 13:41:35.735494+08
50	submission	0002_auto_20170509_1203	2026-11-20 13:41:35.741678+08
51	submission	0005_submission_username	2026-11-20 13:41:35.744696+08
52	submission	0006_auto_20170830_1154	2026-11-20 13:41:35.74935+08
53	submission	0007_auto_20170923_1318	2026-11-20 13:41:35.815622+08
54	submission	0008_submission_ip	2026-11-20 13:41:35.823511+08
55	submission	0009_delete_user_output	2026-11-20 13:41:35.835292+08
56	problem	0002_problem__id	2026-11-20 13:41:35.847716+08
57	problem	0003_auto_20170217_0820	2026-11-20 13:41:35.895882+08
58	problem	0004_auto_20170501_0637	2026-11-20 13:41:35.966677+08
59	problem	0005_auto_20170815_1258	2026-11-20 13:41:35.983317+08
60	problem	0006_auto_20170823_0918	2026-11-20 13:41:36.012119+08
61	problem	0008_auto_20170923_1318	2026-11-20 13:41:36.108869+08
62	problem	0009_auto_20171011_1214	2026-11-20 13:41:36.257815+08
63	problem	0010_problem_spj_compile_ok	2026-11-20 13:41:36.267634+08
64	problem	0011_fix_problem_ac_count	2026-11-20 13:41:36.280254+08
65	problem	0012_auto_20180501_0436	2026-11-20 13:41:36.359469+08
66	problem	0013_problem_io_mode	2026-11-20 13:41:36.369005+08
67	problem	0014_problem_share_submission	2026-11-20 13:41:36.378611+08
68	sessions	0001_initial	2026-11-20 13:41:36.391177+08
69	submission	0011_fix_submission_number	2026-11-20 13:41:36.399925+08
70	submission	0012_auto_20180501_0436	2026-11-20 13:41:36.424806+08
71	class_group	0001_initial	2026-11-29 09:59:07.585803+08
72	class_group	0002_classinvitation	2026-11-29 14:07:20.525194+08
73	class_group	0003_classpaper_classpaperquestion_classpapersubmission	2026-11-29 14:22:48.494346+08
74	class_group	0004_auto_20261129_0841	2026-11-29 16:41:21.488735+08
75	class_group	0005_auto_20261129_0949	2026-11-29 17:50:04.849159+08
76	account	0013_auto_20261129_0958	2026-11-29 17:59:24.31492+08
77	solution	0001_initial	2026-11-29 17:59:24.3974+08
78	class_group	0006_auto_20261130_0022	2026-11-30 08:22:25.630827+08
79	submission	0013_auto_20261130_0033	2026-11-30 08:33:31.164602+08
80	submission	0014_auto_20261130_0045	2026-11-30 08:45:27.211666+08
81	problem	0015_auto_20261201_0416	2026-12-01 12:16:57.502719+08
82	problem	0016_difficulty_simple_medium_hard	2026-12-01 20:16:08.682225+08
83	account	0014_auto_20261201_1252	2026-12-01 20:53:13.112257+08
84	submission	0015_auto_20261201_1252	2026-12-01 20:53:13.126805+08
85	class_group	0007_publicexercise_publicexerciseproblem	2026-12-02 16:51:32.432227+08
86	class_group	0008_auto_20261202_0315	2026-12-02 16:51:32.510912+08
87	class_group	0009_auto_20261202_0439	2026-12-02 16:51:32.600047+08
88	class_group	0010_classpackagesubmission_file_path	2026-12-02 16:51:32.626315+08
89	class_group	0011_classpaper_duration	2026-12-02 16:52:44.407283+08
90	contest	0011_auto_20261205_0811	2026-12-05 20:42:15.45178+08
91	class_group	0012_classpapersubmission_unlocked	2026-12-05 20:42:15.512368+08
92	class_group	0013_classpapersubmission_contest	2026-12-05 20:42:15.541252+08
93	class_group	0014_braingamequestion_braingamescore	2026-12-06 09:43:28.993403+08
94	class_group	0015_braingamescore_game_id	2026-12-06 10:25:01.663067+08
95	class_group	0016_auto_20261206_0938	2026-12-06 21:04:06.812886+08
96	class_group	0017_articlecomment_articlefavorite_articlelike	2026-12-06 21:04:06.952326+08
97	class_group	0018_articlecategory	2026-12-06 21:04:06.970141+08
\.


--
-- Data for Name: options_sysoptions; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.options_sysoptions (id, key, value) FROM stdin;
1	website_base_url	"http://127.0.0.1"
5	allow_register	true
6	submission_list_show_all	true
7	smtp_config	{}
9	throttling	{"ip": {"capacity": 100, "fill_rate": 0.1, "default_capacity": 50}, "user": {"capacity": 20, "fill_rate": 0.03, "default_capacity": 10}}
10	languages	[{"spj": {"config": {"command": "{exe_path} {in_file_path} {user_out_file_path}", "exe_name": "spj-{spj_version}", "seccomp_rule": "c_cpp"}, "compile": {"exe_name": "spj-{spj_version}", "src_name": "spj-{spj_version}.c", "max_memory": 1073741824, "max_cpu_time": 3000, "max_real_time": 10000, "compile_command": "/usr/bin/gcc -DONLINE_JUDGE -O2 -w -fmax-errors=3 -std=c17 {src_path} -lm -o {exe_path}"}}, "name": "C", "config": {"run": {"env": ["LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "command": "{exe_path}", "seccomp_rule": {"File IO": "c_cpp_file_io", "Standard IO": "c_cpp"}}, "compile": {"exe_name": "main", "src_name": "main.c", "max_memory": 268435456, "max_cpu_time": 3000, "max_real_time": 10000, "compile_command": "/usr/bin/gcc -DONLINE_JUDGE -O2 -w -fmax-errors=3 -std=c17 {src_path} -lm -o {exe_path}"}, "template": "//PREPEND BEGIN\\n#include <stdio.h>\\n//PREPEND END\\n\\n//TEMPLATE BEGIN\\nint add(int a, int b) {\\n  // code\\n}\\n//TEMPLATE END\\n\\n//APPEND BEGIN\\nint main() {\\n  printf(\\"%d\\n\\", add(1, 2));\\n  return 0;\\n}\\n//APPEND END"}, "description": "GCC 13", "content_type": "text/x-csrc"}, {"spj": {"config": {"command": "{exe_path} {in_file_path} {user_out_file_path}", "exe_name": "spj-{spj_version}", "seccomp_rule": "c_cpp"}, "compile": {"exe_name": "spj-{spj_version}", "src_name": "spj-{spj_version}.cpp", "max_memory": 1073741824, "max_cpu_time": 10000, "max_real_time": 20000, "compile_command": "/usr/bin/g++ -DONLINE_JUDGE -O2 -w -fmax-errors=3 -std=c++20 {src_path} -lm -o {exe_path}"}}, "name": "C++", "config": {"run": {"env": ["LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "command": "{exe_path}", "seccomp_rule": {"File IO": "c_cpp_file_io", "Standard IO": "c_cpp"}}, "compile": {"exe_name": "main", "src_name": "main.cpp", "max_memory": 1073741824, "max_cpu_time": 10000, "max_real_time": 20000, "compile_command": "/usr/bin/g++ -DONLINE_JUDGE -O2 -w -fmax-errors=3 -std=c++20 {src_path} -lm -o {exe_path}"}, "template": "//PREPEND BEGIN\\n#include <iostream>\\n//PREPEND END\\n\\n//TEMPLATE BEGIN\\nint add(int a, int b) {\\n  // code\\n}\\n//TEMPLATE END\\n\\n//APPEND BEGIN\\nint main() {\\n  std::cout << add(1, 2) << std::endl;\\n  return 0;\\n}\\n//APPEND END"}, "description": "GCC 13", "content_type": "text/x-c++src"}, {"name": "Java", "config": {"run": {"env": ["LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "command": "/usr/bin/java -cp {exe_dir} -XX:MaxRAM={max_memory}k Main", "seccomp_rule": null, "memory_limit_check_only": 1}, "compile": {"exe_name": "Main", "src_name": "Main.java", "max_memory": -1, "max_cpu_time": 5000, "max_real_time": 10000, "compile_command": "/usr/bin/javac {src_path} -d {exe_dir}"}, "template": "//PREPEND BEGIN\\nclass Main {\\n//PREPEND END\\n\\n//TEMPLATE BEGIN\\n  static int add(int a, int b) {\\n    // code\\n  }\\n//TEMPLATE END\\n\\n//APPEND BEGIN\\n  public static void main(String [] args) {\\n    System.out.println(add(1, 2));\\n  }\\n}\\n//APPEND END"}, "description": "Temurin 21", "content_type": "text/x-java"}, {"name": "Python3", "config": {"run": {"env": ["LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "command": "/usr/bin/python3 -BS {exe_path}", "seccomp_rule": "general"}, "compile": {"exe_name": "solution.py", "src_name": "solution.py", "max_memory": 134217728, "max_cpu_time": 3000, "max_real_time": 10000, "compile_command": "/usr/bin/python3 -m py_compile {src_path}"}, "template": "//PREPEND BEGIN\\n//PREPEND END\\n\\n//TEMPLATE BEGIN\\ndef add(a, b):\\n  # code\\n\\n//TEMPLATE END\\n\\n//APPEND BEGIN\\nprint(add(1, 2))\\n//APPEND END"}, "description": "Python 3.12", "content_type": "text/x-python"}, {"name": "Golang", "config": {"run": {"env": ["GOMAXPROCS=1", "LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "command": "{exe_path}", "seccomp_rule": "golang", "memory_limit_check_only": 1}, "compile": {"env": ["GOCACHE=/tmp", "GOPATH=/tmp", "GOMAXPROCS=1", "LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "exe_name": "main", "src_name": "main.go", "max_memory": 1073741824, "max_cpu_time": 10000, "max_real_time": 20000, "compile_command": "/usr/bin/go build -o {exe_path} {src_path}"}, "template": "//PREPEND BEGIN\\npackage main\\n\\nimport \\"fmt\\"\\n//PREPEND END\\n\\n//TEMPLATE BEGIN\\nfunc add(a int, b int) int {\\n\\t// code\\n}\\n//TEMPLATE END\\n\\n//APPEND BEGIN\\nfunc main() {\\n\\tfmt.Println(add(1, 2))\\n}\\n//APPEND END"}, "description": "Golang 1.22", "content_type": "text/x-go"}, {"name": "JavaScript", "config": {"run": {"env": ["LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "command": "/usr/bin/node {exe_path}", "seccomp_rule": "node", "memory_limit_check_only": 1}, "compile": {"env": ["LANG=en_US.UTF-8", "LANGUAGE=en_US:en", "LC_ALL=en_US.UTF-8"], "exe_name": "main.js", "src_name": "main.js", "max_memory": 1073741824, "max_cpu_time": 3000, "max_real_time": 5000, "compile_command": "/usr/bin/node --check {src_path}"}, "template": "//PREPEND BEGIN\\n//PREPEND END\\n\\n//TEMPLATE BEGIN\\nfunction add(a, b) {\\n  // code\\n}\\n//TEMPLATE END\\n\\n//APPEND BEGIN\\nconsole.log(add(1, 2))\\n//APPEND END"}, "description": "Node.js 20", "content_type": "text/javascript"}]
3	website_name_shortcut	"信息学oj"
8	judge_server_token	"my_qduoj_token_8888"
2	website_name	"信息学oj"
4	website_footer	"<a href=\\"https://beian.miit.gov.cn/\\" target=\\"_blank\\" rel=\\"noopener noreferrer\\">粤ICP备2026182231号</a><br><a href=\\"https://beian.mps.gov.cn/#/query/webSearch?code=44130202001827\\" target=\\"_blank\\" rel=\\"noopener noreferrer\\" style=\\"display:inline-flex;align-items:center;gap:4px\\"><img src=\\"/beian/ghs.png\\" alt=\\"公安备案\\" width=\\"20\\" height=\\"20\\" style=\\"border:0;display:block\\">粤公网安备44130202001827号</a>"
\.


--
-- Data for Name: paper_category; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.paper_category (id, name, order_index, create_time) FROM stdin;
4	单元测试	0	2026-11-29 16:46:42.395155+08
5	GESP 等级考试真题	0	2026-12-03 21:18:51.341508+08
6	CSP-J第一轮	0	2026-12-04 08:21:17.481862+08
7	CSP-S第一轮	0	2026-12-04 08:21:24.667473+08
\.


--
-- Data for Name: problem_tag; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.problem_tag (id, name) FROM stdin;
2	日期
3	模拟
4	闰年
5	计数
6	一本通编程启蒙
7	循环
8	字符串
9	分支问题
10	字符型
11	基础问题
12	数组问题
13	函数
14	函数问题
15	二维数组
16	递归
17	进制转换
18	递推
19	贪心
20	分治
21	高精度算法
22	动态规划
23	背包问题
24	二分
25	'进制转换 '
26	回溯
27	容器
28	结构体
29	深搜
30	广搜
31	USACO
32	普及组复赛
33	noip普及组
34	'容器 '
35	noip复赛
36	蓝桥杯
37	并查集
38	数组
39	队列
40	'二分 '
41	背包
42	哈希
43	埃筛
44	' 广搜'
45	图论
46	图的遍历
47	欧拉路
48	区间动归
49	前缀和差分
50	'深搜 '
51	邻接表
52	Markdown示例
53	ALL
54	NOIP
55	NOIP提高组
56	NOIP普及组
57	市赛
58	省赛
59	埃氏筛及欧拉筛
60	区间DP
61	前缀和
62	差分
63	蓝桥杯-算法训练
64	蓝桥杯-算法提高
65	蓝桥杯-基础练习
66	蓝桥杯-历届试题
67	蓝桥杯-入门训练
68	链表
69	C/C++（2级）
70	排序
71	C/C++（1级）
72	C/C++（4级）
73	C/C++（3级）
74	组合计数
75	二叉树
76	数学
77	搜索
78	枚举
79	数论
80	拓扑排序
81	C/C++（5级）
82	栈
83	C/C++（6级）
84	状态压缩
85	一本通在线评测
86	C/C++（7级）
87	堆
88	最短路
89	C/C++（8级）
90	树状数组
91	浮点输出
92	输入输出
93	洛谷月赛
94	2012
95	NOIp 普及组
96	素数判断,质数,筛法
97	排列组合
98	2017
99	洛谷原创
100	组合数学
101	2004
102	2016
103	2008
104	最大公约数,gcd
105	2005
106	2006
107	COCI
108	高精度
109	1998
110	2013
111	2002
112	2015
113	2011
114	斐波那契,Fibonacci
115	2018
116	不定方程
117	NOIp 提高组
118	2001
119	各省省选
120	安徽
121	2014
122	期望
123	进制
124	NOI 导刊
125	GESP
126	GESP一级
127	GESP二级
128	GESP三级
129	GESP四级
130	GESP五级
131	GESP六级
132	GESP七级
133	GESP八级
134	矩阵
135	二维前缀和
136	区间查询
137	区间修改
138	浮点数
139	一维差分
140	矩形查询
141	FATE_YO
142	CSP-J
143	2019
144	price::50
145	source::ccf
146	2020
147	2021
148	2022
149	2023
150	GESP真题
151	洛谷
152	等级考试
153	CSP提高组
154	CSP普及组
155	经典题目
156	线性表
157	自创题目
158	贪心算法
159	字典序
160	模拟算法
161	递归算法
162	循环语句
163	选择语句
164	一本通
165	HAOI
166	早于 2010
167	三分
168	剪枝
169	ICPC
170	World Final
171	KMP
172	Special Judge
173	POI
174	BalticOI
175	Trie树
176	异或
177	HNOI
178	AC自动机
179	JSOI
180	TJOI
181	最小生成树
182	矩阵树定理
183	CEOI
184	k 短路
185	CQOI
186	负环
187	分数规划
188	ZJOI
189	IOI
190	APIO
191	2-SAT
192	欧拉回路
193	RMQ
194	滑动窗口
195	线段树
196	单调栈
197	AHOI
198	LCA
199	树上差分
200	平衡树
201	虚树
202	树链剖分
203	SDOI
204	NOI
205	树形 DP
206	CTSC
207	树的直径
208	基环树
209	数位 DP
210	SCOI
211	2010
212	单调队列
213	DP
214	斜率优化
215	Codeforces
216	快速幂
217	质因数分解
218	扩展欧几里德算法
219	中国剩余定理
220	Baby Step Giant Step
221	Lucas 定理
222	Catalan 数
223	博弈论
224	蓝桥等考
225	分支判断
226	山东CSP
227	普及+
228	DFS
229	CSP
230	树
231	离散化
232	位运算
233	数据结构
234	矩阵乘法
235	数列
236	链表list
237	杭电多校2023第一场
238	杭电多校2023第二场
239	MXJ
240	炼石
241	二分查找
242	双指针
243	四级
244	*
245	结构体排序
246	202603
247	202512
248	函数与递归
249	202306
250	202309
251	202409
252	while循环
253	入门
254	break
255	累加
256	continue
257	质数
258	短除法
259	质因数
260	输出格式
261	C++基础
262	整数溢出
263	浮点精度
264	C++
265	第二轮
266	CSP-S
267	Python
268	编程题
\.


--
-- Data for Name: user_profile; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.user_profile (id, acm_problems_status, avatar, blog, mood, accepted_number, submission_number, github, school, major, user_id, total_score, oi_problems_status, real_name, language, can_publish_solution, coin_rewarded_problems, coins) FROM stdin;
8	{}	/public/avatar/default.png	\N	\N	3	15	\N	\N	\N	8	300	{"problems": {"4": {"_id": "Z1012", "score": 100, "status": 0}, "5": {"_id": "Z1013", "score": 100, "status": 0}, "1683": {"_id": "A1", "score": 100, "status": 0}}}	示例学生	\N	f	[1683]	1
13	{}	/public/avatar/default.png	\N	\N	0	0	\N	\N	\N	13	0	{}	\N	\N	f	[]	0
14	{}	/public/avatar/default.png	\N	\N	0	0	\N	\N	\N	14	0	{}	\N	\N	f	[]	0
15	{}	/public/avatar/default.png	\N	\N	0	0	\N	\N	\N	15	0	{}	\N	\N	f	[]	0
16	{}	/public/avatar/default.png	\N	\N	0	0	\N	\N	\N	16	0	{}	\N	\N	f	[]	0
3	{"problems": {"7": {"_id": "E2EJUDGE1", "status": 0}}}	/public/avatar/default.png	\N	\N	1	2	\N	\N	\N	3	0	{}	student0	\N	f	[]	0
21	{}	/public/avatar/default.png	\N	\N	0	0	\N	\N	\N	21	0	{}	\N	\N	f	[]	0
10	{}	/public/avatar/default.png	\N	\N	2	4	\N	\N	\N	10	200	{"problems": {"1554": {"_id": "MD001", "score": 100, "status": 0}, "1683": {"_id": "A1", "score": 100, "status": 0}, "1684": {"_id": "A2", "score": 0, "status": -1}}}	\N	\N	f	[1554, 1683]	2
28	{}	/public/avatar/default.png	\N	\N	0	0	\N	\N	\N	28	0	{}	student2	\N	f	[]	0
25	{}	/public/avatar/default.png	\N	\N	0	1	\N	\N	\N	25	0	{"problems": {"4": {"_id": "Z1012", "score": 0, "status": -1}}}	\N	\N	f	[]	0
27	{}	/public/avatar/default.png	\N	\N	0	0	\N	\N	\N	27	0	{}	teacher1	\N	f	[]	0
29	{}	/public/avatar/default.png	\N	\N	1	5	\N	\N	\N	30	100	{"problems": {"1554": {"_id": "MD001", "score": 100, "status": 0}}}	\N	\N	f	[1554]	1
26	{}	/public/avatar/d44b7b3255.png	\N	\N	1	3	\N	\N	\N	26	100	{"problems": {"1554": {"_id": "MD001", "score": 100, "status": 0}}}	teacher	\N	f	[]	0
1	{"problems": {"1": {"_id": "E2E1001", "status": 0}, "2": {"_id": "E2E1002", "status": 0}, "7": {"_id": "E2EJUDGE1", "status": 0}}}	/public/avatar/a4801e1037.png	\N	\N	8	36	\N	\N	\N	1	500	{"problems": {"4": {"_id": "Z1012", "score": 0, "status": 4}, "5": {"_id": "Z1013", "score": 100, "status": 0}, "6": {"_id": "Z1014", "score": 0, "status": 4}, "1256": {"_id": "D746", "score": 100, "status": 0}, "1554": {"_id": "MD001", "score": 100, "status": 0}, "1683": {"_id": "A1", "score": 100, "status": 0}, "8516": {"_id": "A6264", "score": 100, "status": 0}}}	\N	zh-CN	f	[1683, 1554]	2
\.


--
-- Name: announcement_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.announcement_id_seq', 1, false);


--
-- Name: article_category_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.article_category_id_seq', 1, false);


--
-- Name: auth_group_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_group_id_seq', 1, false);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_group_permissions_id_seq', 1, false);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.auth_permission_id_seq', 176, true);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_content_type_id_seq', 44, true);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.django_migrations_id_seq', 97, true);


--
-- Name: options_sysoptions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.options_sysoptions_id_seq', 10, true);


--
-- Name: paper_category_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.paper_category_id_seq', 7, true);


--
-- Name: problem_tag_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.problem_tag_id_seq', 268, true);


--
-- Name: user_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.user_id_seq', 30, true);


--
-- Name: user_profile_id_seq; Type: SEQUENCE SET; Schema: public; Owner: -
--

SELECT pg_catalog.setval('public.user_profile_id_seq', 29, true);


--
-- PostgreSQL database dump complete
--

