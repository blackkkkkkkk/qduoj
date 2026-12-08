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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: acm_contest_rank; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.acm_contest_rank (
    id integer NOT NULL,
    submission_number integer NOT NULL,
    accepted_number integer NOT NULL,
    total_time integer NOT NULL,
    submission_info jsonb NOT NULL,
    contest_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: acm_contest_rank_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.acm_contest_rank_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: acm_contest_rank_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.acm_contest_rank_id_seq OWNED BY public.acm_contest_rank.id;


--
-- Name: announcement; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.announcement (
    id integer NOT NULL,
    title text NOT NULL,
    content text NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone NOT NULL,
    visible boolean NOT NULL,
    created_by_id integer NOT NULL
);


--
-- Name: announcement_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.announcement_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: announcement_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.announcement_id_seq OWNED BY public.announcement.id;


--
-- Name: article; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.article (
    id integer NOT NULL,
    title text NOT NULL,
    content text NOT NULL,
    category text NOT NULL,
    visible boolean NOT NULL,
    pinned boolean NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone NOT NULL,
    created_by_id integer NOT NULL
);


--
-- Name: article_category; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.article_category (
    id integer NOT NULL,
    name text NOT NULL,
    order_index integer NOT NULL,
    create_time timestamp with time zone NOT NULL
);


--
-- Name: article_category_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.article_category_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: article_category_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.article_category_id_seq OWNED BY public.article_category.id;


--
-- Name: article_comment; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.article_comment (
    id integer NOT NULL,
    content text NOT NULL,
    create_time timestamp with time zone NOT NULL,
    article_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: article_comment_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.article_comment_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: article_comment_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.article_comment_id_seq OWNED BY public.article_comment.id;


--
-- Name: article_favorite; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.article_favorite (
    id integer NOT NULL,
    create_time timestamp with time zone NOT NULL,
    article_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: article_favorite_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.article_favorite_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: article_favorite_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.article_favorite_id_seq OWNED BY public.article_favorite.id;


--
-- Name: article_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.article_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: article_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.article_id_seq OWNED BY public.article.id;


--
-- Name: article_like; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.article_like (
    id integer NOT NULL,
    create_time timestamp with time zone NOT NULL,
    article_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: article_like_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.article_like_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: article_like_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.article_like_id_seq OWNED BY public.article_like.id;


--
-- Name: auth_group; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_group (
    id integer NOT NULL,
    name character varying(150) NOT NULL
);


--
-- Name: auth_group_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.auth_group_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: auth_group_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.auth_group_id_seq OWNED BY public.auth_group.id;


--
-- Name: auth_group_permissions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_group_permissions (
    id integer NOT NULL,
    group_id integer NOT NULL,
    permission_id integer NOT NULL
);


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.auth_group_permissions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: auth_group_permissions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.auth_group_permissions_id_seq OWNED BY public.auth_group_permissions.id;


--
-- Name: auth_permission; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.auth_permission (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    content_type_id integer NOT NULL,
    codename character varying(100) NOT NULL
);


--
-- Name: auth_permission_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.auth_permission_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: auth_permission_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.auth_permission_id_seq OWNED BY public.auth_permission.id;


--
-- Name: brain_game_question; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.brain_game_question (
    id integer NOT NULL,
    question_type text NOT NULL,
    content text NOT NULL,
    options jsonb NOT NULL,
    answer jsonb NOT NULL,
    category text NOT NULL,
    difficulty text NOT NULL,
    tip text NOT NULL,
    order_index integer NOT NULL,
    visible boolean NOT NULL,
    create_time timestamp with time zone NOT NULL
);


--
-- Name: brain_game_question_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.brain_game_question_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: brain_game_question_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.brain_game_question_id_seq OWNED BY public.brain_game_question.id;


--
-- Name: brain_game_score; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.brain_game_score (
    id integer NOT NULL,
    nickname text NOT NULL,
    score integer NOT NULL,
    right_count integer NOT NULL,
    wrong_count integer NOT NULL,
    rank_name text NOT NULL,
    create_time timestamp with time zone NOT NULL,
    user_id integer,
    game_id text NOT NULL
);


--
-- Name: brain_game_score_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.brain_game_score_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: brain_game_score_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.brain_game_score_id_seq OWNED BY public.brain_game_score.id;


--
-- Name: class_exercise; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_exercise (
    id integer NOT NULL,
    title text NOT NULL,
    description text NOT NULL,
    rule_type text NOT NULL,
    start_time timestamp with time zone NOT NULL,
    end_time timestamp with time zone,
    visible boolean NOT NULL,
    real_time_rank boolean NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone NOT NULL,
    class_info_id integer NOT NULL,
    created_by_id integer NOT NULL,
    exercise_mode text NOT NULL
);


--
-- Name: class_exercise_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_exercise_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_exercise_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_exercise_id_seq OWNED BY public.class_exercise.id;


--
-- Name: class_exercise_paper; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_exercise_paper (
    id integer NOT NULL,
    order_index integer NOT NULL,
    exercise_id integer NOT NULL,
    paper_id integer NOT NULL
);


--
-- Name: class_exercise_paper_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_exercise_paper_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_exercise_paper_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_exercise_paper_id_seq OWNED BY public.class_exercise_paper.id;


--
-- Name: class_exercise_problem; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_exercise_problem (
    id integer NOT NULL,
    order_index integer NOT NULL,
    score integer NOT NULL,
    exercise_id integer NOT NULL,
    problem_id integer NOT NULL,
    bundle_mode boolean NOT NULL,
    bundles jsonb NOT NULL
);


--
-- Name: class_exercise_problem_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_exercise_problem_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_exercise_problem_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_exercise_problem_id_seq OWNED BY public.class_exercise_problem.id;


--
-- Name: class_info; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_info (
    id integer NOT NULL,
    name text NOT NULL,
    description text NOT NULL,
    join_password text,
    visible boolean NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone NOT NULL,
    created_by_id integer NOT NULL
);


--
-- Name: class_info_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_info_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_info_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_info_id_seq OWNED BY public.class_info.id;


--
-- Name: class_invitation; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_invitation (
    id integer NOT NULL,
    status text NOT NULL,
    create_time timestamp with time zone NOT NULL,
    update_time timestamp with time zone NOT NULL,
    class_info_id integer NOT NULL,
    invited_by_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: class_invitation_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_invitation_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_invitation_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_invitation_id_seq OWNED BY public.class_invitation.id;


--
-- Name: class_member; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_member (
    id integer NOT NULL,
    role text NOT NULL,
    join_time timestamp with time zone NOT NULL,
    class_info_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: class_member_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_member_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_member_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_member_id_seq OWNED BY public.class_member.id;


--
-- Name: class_package_submission; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_package_submission (
    id integer NOT NULL,
    file_name text NOT NULL,
    submissions jsonb NOT NULL,
    create_time timestamp with time zone NOT NULL,
    exercise_id integer NOT NULL,
    user_id integer NOT NULL,
    sources jsonb NOT NULL,
    status text NOT NULL,
    file_path text NOT NULL
);


--
-- Name: class_package_submission_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_package_submission_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_package_submission_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_package_submission_id_seq OWNED BY public.class_package_submission.id;


--
-- Name: class_paper; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_paper (
    id integer NOT NULL,
    title text NOT NULL,
    description text NOT NULL,
    start_time timestamp with time zone NOT NULL,
    end_time timestamp with time zone,
    visible boolean NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone NOT NULL,
    class_info_id integer,
    created_by_id integer NOT NULL,
    category_id integer,
    duration integer NOT NULL
);


--
-- Name: class_paper_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_paper_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_paper_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_paper_id_seq OWNED BY public.class_paper.id;


--
-- Name: class_paper_question; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_paper_question (
    id integer NOT NULL,
    question_type text NOT NULL,
    content text NOT NULL,
    options jsonb NOT NULL,
    answer jsonb NOT NULL,
    score integer NOT NULL,
    analysis text NOT NULL,
    order_index integer NOT NULL,
    paper_id integer NOT NULL
);


--
-- Name: class_paper_question_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_paper_question_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_paper_question_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_paper_question_id_seq OWNED BY public.class_paper_question.id;


--
-- Name: class_paper_submission; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.class_paper_submission (
    id integer NOT NULL,
    answers jsonb NOT NULL,
    score integer NOT NULL,
    detail jsonb NOT NULL,
    create_time timestamp with time zone NOT NULL,
    paper_id integer NOT NULL,
    user_id integer NOT NULL,
    unlocked boolean NOT NULL,
    contest_id integer,
    exam_id integer
);


--
-- Name: class_paper_submission_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.class_paper_submission_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: class_paper_submission_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.class_paper_submission_id_seq OWNED BY public.class_paper_submission.id;


--
-- Name: contest; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contest (
    id integer NOT NULL,
    title text NOT NULL,
    description text NOT NULL,
    real_time_rank boolean NOT NULL,
    password text,
    rule_type text NOT NULL,
    start_time timestamp with time zone NOT NULL,
    end_time timestamp with time zone NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone NOT NULL,
    visible boolean NOT NULL,
    created_by_id integer NOT NULL,
    allowed_ip_ranges jsonb NOT NULL
);


--
-- Name: contest_announcement; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contest_announcement (
    id integer NOT NULL,
    title text NOT NULL,
    content text NOT NULL,
    create_time timestamp with time zone NOT NULL,
    contest_id integer NOT NULL,
    created_by_id integer NOT NULL,
    visible boolean NOT NULL
);


--
-- Name: contest_announcement_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.contest_announcement_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: contest_announcement_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.contest_announcement_id_seq OWNED BY public.contest_announcement.id;


--
-- Name: contest_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.contest_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: contest_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.contest_id_seq OWNED BY public.contest.id;


--
-- Name: contest_paper; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contest_paper (
    id integer NOT NULL,
    order_index integer NOT NULL,
    create_time timestamp with time zone NOT NULL,
    contest_id integer NOT NULL,
    paper_id integer NOT NULL
);


--
-- Name: contest_paper_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.contest_paper_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: contest_paper_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.contest_paper_id_seq OWNED BY public.contest_paper.id;


--
-- Name: django_content_type; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_content_type (
    id integer NOT NULL,
    app_label character varying(100) NOT NULL,
    model character varying(100) NOT NULL
);


--
-- Name: django_content_type_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.django_content_type_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: django_content_type_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.django_content_type_id_seq OWNED BY public.django_content_type.id;


--
-- Name: django_dramatiq_task; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_dramatiq_task (
    id uuid NOT NULL,
    status character varying(8) NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    message_data bytea NOT NULL,
    actor_name character varying(300),
    queue_name character varying(100)
);


--
-- Name: django_migrations; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_migrations (
    id integer NOT NULL,
    app character varying(255) NOT NULL,
    name character varying(255) NOT NULL,
    applied timestamp with time zone NOT NULL
);


--
-- Name: django_migrations_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.django_migrations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: django_migrations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.django_migrations_id_seq OWNED BY public.django_migrations.id;


--
-- Name: django_session; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.django_session (
    session_key character varying(40) NOT NULL,
    session_data text NOT NULL,
    expire_date timestamp with time zone NOT NULL
);


--
-- Name: exam; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.exam (
    id integer NOT NULL,
    title text NOT NULL,
    description text NOT NULL,
    start_time timestamp with time zone NOT NULL,
    end_time timestamp with time zone NOT NULL,
    duration integer NOT NULL,
    visible boolean NOT NULL,
    create_time timestamp with time zone NOT NULL,
    created_by_id integer NOT NULL
);


--
-- Name: exam_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.exam_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: exam_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.exam_id_seq OWNED BY public.exam.id;


--
-- Name: exam_paper; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.exam_paper (
    id integer NOT NULL,
    order_index integer NOT NULL,
    exam_id integer NOT NULL,
    paper_id integer NOT NULL
);


--
-- Name: exam_paper_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.exam_paper_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: exam_paper_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.exam_paper_id_seq OWNED BY public.exam_paper.id;


--
-- Name: judge_server; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.judge_server (
    id integer NOT NULL,
    hostname text NOT NULL,
    ip text,
    judger_version text NOT NULL,
    cpu_core integer NOT NULL,
    memory_usage double precision NOT NULL,
    cpu_usage double precision NOT NULL,
    last_heartbeat timestamp with time zone NOT NULL,
    create_time timestamp with time zone NOT NULL,
    task_number integer NOT NULL,
    service_url text,
    is_disabled boolean NOT NULL
);


--
-- Name: judge_server_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.judge_server_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: judge_server_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.judge_server_id_seq OWNED BY public.judge_server.id;


--
-- Name: oi_contest_rank; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.oi_contest_rank (
    id integer NOT NULL,
    submission_number integer NOT NULL,
    total_score integer NOT NULL,
    submission_info jsonb NOT NULL,
    contest_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: oi_contest_rank_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.oi_contest_rank_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: oi_contest_rank_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.oi_contest_rank_id_seq OWNED BY public.oi_contest_rank.id;


--
-- Name: options_sysoptions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.options_sysoptions (
    id integer NOT NULL,
    key text NOT NULL,
    value jsonb NOT NULL
);


--
-- Name: options_sysoptions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.options_sysoptions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: options_sysoptions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.options_sysoptions_id_seq OWNED BY public.options_sysoptions.id;


--
-- Name: paper_category; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.paper_category (
    id integer NOT NULL,
    name text NOT NULL,
    order_index integer NOT NULL,
    create_time timestamp with time zone NOT NULL
);


--
-- Name: paper_category_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.paper_category_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: paper_category_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.paper_category_id_seq OWNED BY public.paper_category.id;


--
-- Name: problem; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.problem (
    id integer NOT NULL,
    title text NOT NULL,
    description text NOT NULL,
    input_description text NOT NULL,
    output_description text NOT NULL,
    samples jsonb NOT NULL,
    test_case_id text NOT NULL,
    test_case_score jsonb NOT NULL,
    hint text,
    languages jsonb NOT NULL,
    template jsonb NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone,
    time_limit integer NOT NULL,
    memory_limit integer NOT NULL,
    spj boolean NOT NULL,
    spj_language text,
    spj_code text,
    spj_version text,
    rule_type text NOT NULL,
    visible boolean NOT NULL,
    difficulty text NOT NULL,
    source text,
    submission_number bigint NOT NULL,
    accepted_number bigint NOT NULL,
    created_by_id integer NOT NULL,
    _id text NOT NULL,
    statistic_info jsonb NOT NULL,
    total_score integer NOT NULL,
    contest_id integer,
    is_public boolean NOT NULL,
    spj_compile_ok boolean NOT NULL,
    io_mode jsonb NOT NULL,
    share_submission boolean NOT NULL,
    content_format text NOT NULL
);


--
-- Name: problem_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.problem_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: problem_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.problem_id_seq OWNED BY public.problem.id;


--
-- Name: problem_solution; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.problem_solution (
    id integer NOT NULL,
    title text NOT NULL,
    content text NOT NULL,
    is_hidden boolean NOT NULL,
    create_time timestamp with time zone NOT NULL,
    update_time timestamp with time zone NOT NULL,
    author_id integer NOT NULL,
    problem_id integer NOT NULL
);


--
-- Name: problem_solution_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.problem_solution_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: problem_solution_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.problem_solution_id_seq OWNED BY public.problem_solution.id;


--
-- Name: problem_tag; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.problem_tag (
    id integer NOT NULL,
    name text NOT NULL
);


--
-- Name: problem_tag_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.problem_tag_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: problem_tag_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.problem_tag_id_seq OWNED BY public.problem_tag.id;


--
-- Name: problem_tags; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.problem_tags (
    id integer NOT NULL,
    problem_id integer NOT NULL,
    problemtag_id integer NOT NULL
);


--
-- Name: problem_tags_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.problem_tags_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: problem_tags_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.problem_tags_id_seq OWNED BY public.problem_tags.id;


--
-- Name: public_exercise; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.public_exercise (
    id integer NOT NULL,
    title text NOT NULL,
    description text NOT NULL,
    category text NOT NULL,
    visible boolean NOT NULL,
    create_time timestamp with time zone NOT NULL,
    last_update_time timestamp with time zone NOT NULL,
    created_by_id integer NOT NULL
);


--
-- Name: public_exercise_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.public_exercise_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: public_exercise_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.public_exercise_id_seq OWNED BY public.public_exercise.id;


--
-- Name: public_exercise_problem; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.public_exercise_problem (
    id integer NOT NULL,
    order_index integer NOT NULL,
    score integer NOT NULL,
    exercise_id integer NOT NULL,
    problem_id integer NOT NULL,
    section_id integer
);


--
-- Name: public_exercise_problem_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.public_exercise_problem_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: public_exercise_problem_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.public_exercise_problem_id_seq OWNED BY public.public_exercise_problem.id;


--
-- Name: public_exercise_section; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.public_exercise_section (
    id integer NOT NULL,
    name text NOT NULL,
    order_index integer NOT NULL,
    exercise_id integer NOT NULL
);


--
-- Name: public_exercise_section_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.public_exercise_section_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: public_exercise_section_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.public_exercise_section_id_seq OWNED BY public.public_exercise_section.id;


--
-- Name: solution_comment; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.solution_comment (
    id integer NOT NULL,
    content text NOT NULL,
    create_time timestamp with time zone NOT NULL,
    solution_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: solution_comment_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.solution_comment_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: solution_comment_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.solution_comment_id_seq OWNED BY public.solution_comment.id;


--
-- Name: solution_like; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.solution_like (
    id integer NOT NULL,
    create_time timestamp with time zone NOT NULL,
    solution_id integer NOT NULL,
    user_id integer NOT NULL
);


--
-- Name: solution_like_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.solution_like_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: solution_like_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.solution_like_id_seq OWNED BY public.solution_like.id;


--
-- Name: submission; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.submission (
    id text NOT NULL,
    contest_id integer,
    problem_id integer NOT NULL,
    create_time timestamp with time zone NOT NULL,
    user_id integer NOT NULL,
    code text NOT NULL,
    result integer NOT NULL,
    info jsonb NOT NULL,
    language text NOT NULL,
    shared boolean NOT NULL,
    statistic_info jsonb NOT NULL,
    username text NOT NULL,
    ip text,
    io_mode_override jsonb,
    exercise_id integer,
    coin_reward integer NOT NULL
);


--
-- Name: user; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public."user" (
    id integer NOT NULL,
    password character varying(128) NOT NULL,
    last_login timestamp with time zone,
    username text NOT NULL,
    email text,
    create_time timestamp with time zone,
    admin_type text NOT NULL,
    reset_password_token text,
    reset_password_token_expire_time timestamp with time zone,
    auth_token text,
    two_factor_auth boolean NOT NULL,
    tfa_token text,
    open_api boolean NOT NULL,
    open_api_appkey text,
    is_disabled boolean NOT NULL,
    problem_permission text NOT NULL,
    session_keys jsonb NOT NULL
);


--
-- Name: user_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.user_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: user_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.user_id_seq OWNED BY public."user".id;


--
-- Name: user_profile; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.user_profile (
    id integer NOT NULL,
    acm_problems_status jsonb NOT NULL,
    avatar text NOT NULL,
    blog character varying(200),
    mood text,
    accepted_number integer NOT NULL,
    submission_number integer NOT NULL,
    github text,
    school text,
    major text,
    user_id integer NOT NULL,
    total_score bigint NOT NULL,
    oi_problems_status jsonb NOT NULL,
    real_name text,
    language text,
    can_publish_solution boolean NOT NULL,
    coin_rewarded_problems jsonb NOT NULL,
    coins integer NOT NULL
);


--
-- Name: user_profile_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.user_profile_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: user_profile_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.user_profile_id_seq OWNED BY public.user_profile.id;


--
-- Name: acm_contest_rank id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.acm_contest_rank ALTER COLUMN id SET DEFAULT nextval('public.acm_contest_rank_id_seq'::regclass);


--
-- Name: announcement id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.announcement ALTER COLUMN id SET DEFAULT nextval('public.announcement_id_seq'::regclass);


--
-- Name: article id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article ALTER COLUMN id SET DEFAULT nextval('public.article_id_seq'::regclass);


--
-- Name: article_category id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_category ALTER COLUMN id SET DEFAULT nextval('public.article_category_id_seq'::regclass);


--
-- Name: article_comment id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_comment ALTER COLUMN id SET DEFAULT nextval('public.article_comment_id_seq'::regclass);


--
-- Name: article_favorite id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_favorite ALTER COLUMN id SET DEFAULT nextval('public.article_favorite_id_seq'::regclass);


--
-- Name: article_like id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_like ALTER COLUMN id SET DEFAULT nextval('public.article_like_id_seq'::regclass);


--
-- Name: auth_group id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group ALTER COLUMN id SET DEFAULT nextval('public.auth_group_id_seq'::regclass);


--
-- Name: auth_group_permissions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions ALTER COLUMN id SET DEFAULT nextval('public.auth_group_permissions_id_seq'::regclass);


--
-- Name: auth_permission id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission ALTER COLUMN id SET DEFAULT nextval('public.auth_permission_id_seq'::regclass);


--
-- Name: brain_game_question id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brain_game_question ALTER COLUMN id SET DEFAULT nextval('public.brain_game_question_id_seq'::regclass);


--
-- Name: brain_game_score id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brain_game_score ALTER COLUMN id SET DEFAULT nextval('public.brain_game_score_id_seq'::regclass);


--
-- Name: class_exercise id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise ALTER COLUMN id SET DEFAULT nextval('public.class_exercise_id_seq'::regclass);


--
-- Name: class_exercise_paper id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_paper ALTER COLUMN id SET DEFAULT nextval('public.class_exercise_paper_id_seq'::regclass);


--
-- Name: class_exercise_problem id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_problem ALTER COLUMN id SET DEFAULT nextval('public.class_exercise_problem_id_seq'::regclass);


--
-- Name: class_info id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_info ALTER COLUMN id SET DEFAULT nextval('public.class_info_id_seq'::regclass);


--
-- Name: class_invitation id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_invitation ALTER COLUMN id SET DEFAULT nextval('public.class_invitation_id_seq'::regclass);


--
-- Name: class_member id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_member ALTER COLUMN id SET DEFAULT nextval('public.class_member_id_seq'::regclass);


--
-- Name: class_package_submission id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_package_submission ALTER COLUMN id SET DEFAULT nextval('public.class_package_submission_id_seq'::regclass);


--
-- Name: class_paper id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper ALTER COLUMN id SET DEFAULT nextval('public.class_paper_id_seq'::regclass);


--
-- Name: class_paper_question id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_question ALTER COLUMN id SET DEFAULT nextval('public.class_paper_question_id_seq'::regclass);


--
-- Name: class_paper_submission id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_submission ALTER COLUMN id SET DEFAULT nextval('public.class_paper_submission_id_seq'::regclass);


--
-- Name: contest id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest ALTER COLUMN id SET DEFAULT nextval('public.contest_id_seq'::regclass);


--
-- Name: contest_announcement id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_announcement ALTER COLUMN id SET DEFAULT nextval('public.contest_announcement_id_seq'::regclass);


--
-- Name: contest_paper id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_paper ALTER COLUMN id SET DEFAULT nextval('public.contest_paper_id_seq'::regclass);


--
-- Name: django_content_type id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_content_type ALTER COLUMN id SET DEFAULT nextval('public.django_content_type_id_seq'::regclass);


--
-- Name: django_migrations id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_migrations ALTER COLUMN id SET DEFAULT nextval('public.django_migrations_id_seq'::regclass);


--
-- Name: exam id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.exam ALTER COLUMN id SET DEFAULT nextval('public.exam_id_seq'::regclass);


--
-- Name: exam_paper id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.exam_paper ALTER COLUMN id SET DEFAULT nextval('public.exam_paper_id_seq'::regclass);


--
-- Name: judge_server id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.judge_server ALTER COLUMN id SET DEFAULT nextval('public.judge_server_id_seq'::regclass);


--
-- Name: oi_contest_rank id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.oi_contest_rank ALTER COLUMN id SET DEFAULT nextval('public.oi_contest_rank_id_seq'::regclass);


--
-- Name: options_sysoptions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.options_sysoptions ALTER COLUMN id SET DEFAULT nextval('public.options_sysoptions_id_seq'::regclass);


--
-- Name: paper_category id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.paper_category ALTER COLUMN id SET DEFAULT nextval('public.paper_category_id_seq'::regclass);


--
-- Name: problem id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem ALTER COLUMN id SET DEFAULT nextval('public.problem_id_seq'::regclass);


--
-- Name: problem_solution id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_solution ALTER COLUMN id SET DEFAULT nextval('public.problem_solution_id_seq'::regclass);


--
-- Name: problem_tag id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_tag ALTER COLUMN id SET DEFAULT nextval('public.problem_tag_id_seq'::regclass);


--
-- Name: problem_tags id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_tags ALTER COLUMN id SET DEFAULT nextval('public.problem_tags_id_seq'::regclass);


--
-- Name: public_exercise id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise ALTER COLUMN id SET DEFAULT nextval('public.public_exercise_id_seq'::regclass);


--
-- Name: public_exercise_problem id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_problem ALTER COLUMN id SET DEFAULT nextval('public.public_exercise_problem_id_seq'::regclass);


--
-- Name: public_exercise_section id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_section ALTER COLUMN id SET DEFAULT nextval('public.public_exercise_section_id_seq'::regclass);


--
-- Name: solution_comment id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_comment ALTER COLUMN id SET DEFAULT nextval('public.solution_comment_id_seq'::regclass);


--
-- Name: solution_like id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_like ALTER COLUMN id SET DEFAULT nextval('public.solution_like_id_seq'::regclass);


--
-- Name: user id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public."user" ALTER COLUMN id SET DEFAULT nextval('public.user_id_seq'::regclass);


--
-- Name: user_profile id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile ALTER COLUMN id SET DEFAULT nextval('public.user_profile_id_seq'::regclass);


--
-- Name: acm_contest_rank acm_contest_rank_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.acm_contest_rank
    ADD CONSTRAINT acm_contest_rank_pkey PRIMARY KEY (id);


--
-- Name: acm_contest_rank acm_contest_rank_user_id_contest_id_26151d10_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.acm_contest_rank
    ADD CONSTRAINT acm_contest_rank_user_id_contest_id_26151d10_uniq UNIQUE (user_id, contest_id);


--
-- Name: announcement announcement_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.announcement
    ADD CONSTRAINT announcement_pkey PRIMARY KEY (id);


--
-- Name: article_category article_category_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_category
    ADD CONSTRAINT article_category_name_key UNIQUE (name);


--
-- Name: article_category article_category_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_category
    ADD CONSTRAINT article_category_pkey PRIMARY KEY (id);


--
-- Name: article_comment article_comment_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_comment
    ADD CONSTRAINT article_comment_pkey PRIMARY KEY (id);


--
-- Name: article_favorite article_favorite_article_id_user_id_ea267410_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_favorite
    ADD CONSTRAINT article_favorite_article_id_user_id_ea267410_uniq UNIQUE (article_id, user_id);


--
-- Name: article_favorite article_favorite_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_favorite
    ADD CONSTRAINT article_favorite_pkey PRIMARY KEY (id);


--
-- Name: article_like article_like_article_id_user_id_19250996_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_like
    ADD CONSTRAINT article_like_article_id_user_id_19250996_uniq UNIQUE (article_id, user_id);


--
-- Name: article_like article_like_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_like
    ADD CONSTRAINT article_like_pkey PRIMARY KEY (id);


--
-- Name: article article_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article
    ADD CONSTRAINT article_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_name_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_name_key UNIQUE (name);


--
-- Name: auth_group_permissions auth_group_permissions_group_id_permission_id_0cd325b0_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_permission_id_0cd325b0_uniq UNIQUE (group_id, permission_id);


--
-- Name: auth_group_permissions auth_group_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_pkey PRIMARY KEY (id);


--
-- Name: auth_group auth_group_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group
    ADD CONSTRAINT auth_group_pkey PRIMARY KEY (id);


--
-- Name: auth_permission auth_permission_content_type_id_codename_01ab375a_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_codename_01ab375a_uniq UNIQUE (content_type_id, codename);


--
-- Name: auth_permission auth_permission_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_pkey PRIMARY KEY (id);


--
-- Name: brain_game_question brain_game_question_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brain_game_question
    ADD CONSTRAINT brain_game_question_pkey PRIMARY KEY (id);


--
-- Name: brain_game_score brain_game_score_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brain_game_score
    ADD CONSTRAINT brain_game_score_pkey PRIMARY KEY (id);


--
-- Name: class_exercise_paper class_exercise_paper_exercise_id_paper_id_0490d6df_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_paper
    ADD CONSTRAINT class_exercise_paper_exercise_id_paper_id_0490d6df_uniq UNIQUE (exercise_id, paper_id);


--
-- Name: class_exercise_paper class_exercise_paper_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_paper
    ADD CONSTRAINT class_exercise_paper_pkey PRIMARY KEY (id);


--
-- Name: class_exercise class_exercise_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise
    ADD CONSTRAINT class_exercise_pkey PRIMARY KEY (id);


--
-- Name: class_exercise_problem class_exercise_problem_exercise_id_problem_id_318a3918_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_problem
    ADD CONSTRAINT class_exercise_problem_exercise_id_problem_id_318a3918_uniq UNIQUE (exercise_id, problem_id);


--
-- Name: class_exercise_problem class_exercise_problem_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_problem
    ADD CONSTRAINT class_exercise_problem_pkey PRIMARY KEY (id);


--
-- Name: class_info class_info_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_info
    ADD CONSTRAINT class_info_pkey PRIMARY KEY (id);


--
-- Name: class_invitation class_invitation_class_info_id_user_id_a4b048af_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_invitation
    ADD CONSTRAINT class_invitation_class_info_id_user_id_a4b048af_uniq UNIQUE (class_info_id, user_id);


--
-- Name: class_invitation class_invitation_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_invitation
    ADD CONSTRAINT class_invitation_pkey PRIMARY KEY (id);


--
-- Name: class_member class_member_class_info_id_user_id_cbb7e8fc_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_member
    ADD CONSTRAINT class_member_class_info_id_user_id_cbb7e8fc_uniq UNIQUE (class_info_id, user_id);


--
-- Name: class_member class_member_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_member
    ADD CONSTRAINT class_member_pkey PRIMARY KEY (id);


--
-- Name: class_package_submission class_package_submission_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_package_submission
    ADD CONSTRAINT class_package_submission_pkey PRIMARY KEY (id);


--
-- Name: class_paper class_paper_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper
    ADD CONSTRAINT class_paper_pkey PRIMARY KEY (id);


--
-- Name: class_paper_question class_paper_question_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_question
    ADD CONSTRAINT class_paper_question_pkey PRIMARY KEY (id);


--
-- Name: class_paper_submission class_paper_submission_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_submission
    ADD CONSTRAINT class_paper_submission_pkey PRIMARY KEY (id);


--
-- Name: contest_announcement contest_announcement_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_announcement
    ADD CONSTRAINT contest_announcement_pkey PRIMARY KEY (id);


--
-- Name: contest_paper contest_paper_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_paper
    ADD CONSTRAINT contest_paper_pkey PRIMARY KEY (id);


--
-- Name: contest contest_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest
    ADD CONSTRAINT contest_pkey PRIMARY KEY (id);


--
-- Name: django_content_type django_content_type_app_label_model_76bd3d3b_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_app_label_model_76bd3d3b_uniq UNIQUE (app_label, model);


--
-- Name: django_content_type django_content_type_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_content_type
    ADD CONSTRAINT django_content_type_pkey PRIMARY KEY (id);


--
-- Name: django_dramatiq_task django_dramatiq_task_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_dramatiq_task
    ADD CONSTRAINT django_dramatiq_task_pkey PRIMARY KEY (id);


--
-- Name: django_migrations django_migrations_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_migrations
    ADD CONSTRAINT django_migrations_pkey PRIMARY KEY (id);


--
-- Name: django_session django_session_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.django_session
    ADD CONSTRAINT django_session_pkey PRIMARY KEY (session_key);


--
-- Name: exam_paper exam_paper_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.exam_paper
    ADD CONSTRAINT exam_paper_pkey PRIMARY KEY (id);


--
-- Name: exam exam_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.exam
    ADD CONSTRAINT exam_pkey PRIMARY KEY (id);


--
-- Name: judge_server judge_server_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.judge_server
    ADD CONSTRAINT judge_server_pkey PRIMARY KEY (id);


--
-- Name: oi_contest_rank oi_contest_rank_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.oi_contest_rank
    ADD CONSTRAINT oi_contest_rank_pkey PRIMARY KEY (id);


--
-- Name: oi_contest_rank oi_contest_rank_user_id_contest_id_fe51a302_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.oi_contest_rank
    ADD CONSTRAINT oi_contest_rank_user_id_contest_id_fe51a302_uniq UNIQUE (user_id, contest_id);


--
-- Name: options_sysoptions options_sysoptions_key_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.options_sysoptions
    ADD CONSTRAINT options_sysoptions_key_key UNIQUE (key);


--
-- Name: options_sysoptions options_sysoptions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.options_sysoptions
    ADD CONSTRAINT options_sysoptions_pkey PRIMARY KEY (id);


--
-- Name: paper_category paper_category_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.paper_category
    ADD CONSTRAINT paper_category_pkey PRIMARY KEY (id);


--
-- Name: problem problem__id_contest_id_346645fe_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem
    ADD CONSTRAINT problem__id_contest_id_346645fe_uniq UNIQUE (_id, contest_id);


--
-- Name: problem problem_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem
    ADD CONSTRAINT problem_pkey PRIMARY KEY (id);


--
-- Name: problem_solution problem_solution_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_solution
    ADD CONSTRAINT problem_solution_pkey PRIMARY KEY (id);


--
-- Name: problem_tag problem_tag_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_tag
    ADD CONSTRAINT problem_tag_pkey PRIMARY KEY (id);


--
-- Name: problem_tags problem_tags_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_tags
    ADD CONSTRAINT problem_tags_pkey PRIMARY KEY (id);


--
-- Name: problem_tags problem_tags_problem_id_problemtag_id_318459d1_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_tags
    ADD CONSTRAINT problem_tags_problem_id_problemtag_id_318459d1_uniq UNIQUE (problem_id, problemtag_id);


--
-- Name: public_exercise public_exercise_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise
    ADD CONSTRAINT public_exercise_pkey PRIMARY KEY (id);


--
-- Name: public_exercise_problem public_exercise_problem_exercise_id_problem_id_fd419e44_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_problem
    ADD CONSTRAINT public_exercise_problem_exercise_id_problem_id_fd419e44_uniq UNIQUE (exercise_id, problem_id);


--
-- Name: public_exercise_problem public_exercise_problem_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_problem
    ADD CONSTRAINT public_exercise_problem_pkey PRIMARY KEY (id);


--
-- Name: public_exercise_section public_exercise_section_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_section
    ADD CONSTRAINT public_exercise_section_pkey PRIMARY KEY (id);


--
-- Name: solution_comment solution_comment_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_comment
    ADD CONSTRAINT solution_comment_pkey PRIMARY KEY (id);


--
-- Name: solution_like solution_like_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_like
    ADD CONSTRAINT solution_like_pkey PRIMARY KEY (id);


--
-- Name: solution_like solution_like_solution_id_user_id_67329e0e_uniq; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_like
    ADD CONSTRAINT solution_like_solution_id_user_id_67329e0e_uniq UNIQUE (solution_id, user_id);


--
-- Name: submission submission_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.submission
    ADD CONSTRAINT submission_pkey PRIMARY KEY (id);


--
-- Name: user user_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public."user"
    ADD CONSTRAINT user_pkey PRIMARY KEY (id);


--
-- Name: user_profile user_profile_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_pkey PRIMARY KEY (id);


--
-- Name: user_profile user_profile_user_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_user_id_key UNIQUE (user_id);


--
-- Name: user user_username_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public."user"
    ADD CONSTRAINT user_username_key UNIQUE (username);


--
-- Name: acm_contest_rank_contest_id_21030ccd; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX acm_contest_rank_contest_id_21030ccd ON public.acm_contest_rank USING btree (contest_id);


--
-- Name: acm_contest_rank_user_id_40391ab2; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX acm_contest_rank_user_id_40391ab2 ON public.acm_contest_rank USING btree (user_id);


--
-- Name: announcement_created_by_id_359ccf50; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX announcement_created_by_id_359ccf50 ON public.announcement USING btree (created_by_id);


--
-- Name: article_category_name_19f0242a_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_category_name_19f0242a_like ON public.article_category USING btree (name text_pattern_ops);


--
-- Name: article_comment_article_id_4fa145bf; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_comment_article_id_4fa145bf ON public.article_comment USING btree (article_id);


--
-- Name: article_comment_user_id_8d360365; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_comment_user_id_8d360365 ON public.article_comment USING btree (user_id);


--
-- Name: article_created_by_id_e2143df5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_created_by_id_e2143df5 ON public.article USING btree (created_by_id);


--
-- Name: article_favorite_article_id_e4311aac; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_favorite_article_id_e4311aac ON public.article_favorite USING btree (article_id);


--
-- Name: article_favorite_user_id_1b5303f5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_favorite_user_id_1b5303f5 ON public.article_favorite USING btree (user_id);


--
-- Name: article_like_article_id_118b94bf; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_like_article_id_118b94bf ON public.article_like USING btree (article_id);


--
-- Name: article_like_user_id_acd91e57; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX article_like_user_id_acd91e57 ON public.article_like USING btree (user_id);


--
-- Name: auth_group_name_a6ea08ec_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_name_a6ea08ec_like ON public.auth_group USING btree (name varchar_pattern_ops);


--
-- Name: auth_group_permissions_group_id_b120cbf9; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_permissions_group_id_b120cbf9 ON public.auth_group_permissions USING btree (group_id);


--
-- Name: auth_group_permissions_permission_id_84c5c92e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_group_permissions_permission_id_84c5c92e ON public.auth_group_permissions USING btree (permission_id);


--
-- Name: auth_permission_content_type_id_2f476e4b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX auth_permission_content_type_id_2f476e4b ON public.auth_permission USING btree (content_type_id);


--
-- Name: brain_game_score_game_id_341f155e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX brain_game_score_game_id_341f155e ON public.brain_game_score USING btree (game_id);


--
-- Name: brain_game_score_game_id_341f155e_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX brain_game_score_game_id_341f155e_like ON public.brain_game_score USING btree (game_id text_pattern_ops);


--
-- Name: brain_game_score_user_id_414abaab; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX brain_game_score_user_id_414abaab ON public.brain_game_score USING btree (user_id);


--
-- Name: class_exercise_class_info_id_3f2edd83; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_exercise_class_info_id_3f2edd83 ON public.class_exercise USING btree (class_info_id);


--
-- Name: class_exercise_created_by_id_0505cee5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_exercise_created_by_id_0505cee5 ON public.class_exercise USING btree (created_by_id);


--
-- Name: class_exercise_paper_exercise_id_827a7778; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_exercise_paper_exercise_id_827a7778 ON public.class_exercise_paper USING btree (exercise_id);


--
-- Name: class_exercise_paper_paper_id_a0fd0e42; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_exercise_paper_paper_id_a0fd0e42 ON public.class_exercise_paper USING btree (paper_id);


--
-- Name: class_exercise_problem_exercise_id_3908f8dc; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_exercise_problem_exercise_id_3908f8dc ON public.class_exercise_problem USING btree (exercise_id);


--
-- Name: class_exercise_problem_problem_id_957cab30; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_exercise_problem_problem_id_957cab30 ON public.class_exercise_problem USING btree (problem_id);


--
-- Name: class_info_created_by_id_b262f550; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_info_created_by_id_b262f550 ON public.class_info USING btree (created_by_id);


--
-- Name: class_invitation_class_info_id_cb90f193; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_invitation_class_info_id_cb90f193 ON public.class_invitation USING btree (class_info_id);


--
-- Name: class_invitation_invited_by_id_d6d35405; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_invitation_invited_by_id_d6d35405 ON public.class_invitation USING btree (invited_by_id);


--
-- Name: class_invitation_user_id_6bb68960; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_invitation_user_id_6bb68960 ON public.class_invitation USING btree (user_id);


--
-- Name: class_member_class_info_id_63ddffee; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_member_class_info_id_63ddffee ON public.class_member USING btree (class_info_id);


--
-- Name: class_member_user_id_f6f843c8; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_member_user_id_f6f843c8 ON public.class_member USING btree (user_id);


--
-- Name: class_package_submission_exercise_id_2d7dee6c; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_package_submission_exercise_id_2d7dee6c ON public.class_package_submission USING btree (exercise_id);


--
-- Name: class_package_submission_user_id_200775d2; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_package_submission_user_id_200775d2 ON public.class_package_submission USING btree (user_id);


--
-- Name: class_paper_category_id_665dc764; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_category_id_665dc764 ON public.class_paper USING btree (category_id);


--
-- Name: class_paper_class_info_id_88ea6da5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_class_info_id_88ea6da5 ON public.class_paper USING btree (class_info_id);


--
-- Name: class_paper_created_by_id_fcd69da6; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_created_by_id_fcd69da6 ON public.class_paper USING btree (created_by_id);


--
-- Name: class_paper_question_paper_id_6e91f54d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_question_paper_id_6e91f54d ON public.class_paper_question USING btree (paper_id);


--
-- Name: class_paper_submission_contest_id_d91db264; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_submission_contest_id_d91db264 ON public.class_paper_submission USING btree (contest_id);


--
-- Name: class_paper_submission_exam_id_76d7cd77; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_submission_exam_id_76d7cd77 ON public.class_paper_submission USING btree (exam_id);


--
-- Name: class_paper_submission_paper_id_dbf84a24; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_submission_paper_id_dbf84a24 ON public.class_paper_submission USING btree (paper_id);


--
-- Name: class_paper_submission_user_id_3fa6165e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX class_paper_submission_user_id_3fa6165e ON public.class_paper_submission USING btree (user_id);


--
-- Name: contest_announcement_contest_id_a8cb419f; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX contest_announcement_contest_id_a8cb419f ON public.contest_announcement USING btree (contest_id);


--
-- Name: contest_announcement_created_by_id_469a14ce; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX contest_announcement_created_by_id_469a14ce ON public.contest_announcement USING btree (created_by_id);


--
-- Name: contest_created_by_id_a763ca7e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX contest_created_by_id_a763ca7e ON public.contest USING btree (created_by_id);


--
-- Name: contest_paper_contest_id_1e836de7; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX contest_paper_contest_id_1e836de7 ON public.contest_paper USING btree (contest_id);


--
-- Name: contest_paper_paper_id_30ebabd1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX contest_paper_paper_id_30ebabd1 ON public.contest_paper USING btree (paper_id);


--
-- Name: django_dramatiq_task_updated_at_bb623596; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_dramatiq_task_updated_at_bb623596 ON public.django_dramatiq_task USING btree (updated_at);


--
-- Name: django_session_expire_date_a5c62663; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_session_expire_date_a5c62663 ON public.django_session USING btree (expire_date);


--
-- Name: django_session_session_key_c0390e0f_like; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX django_session_session_key_c0390e0f_like ON public.django_session USING btree (session_key varchar_pattern_ops);


--
-- Name: exam_created_by_id_b3f5dca0; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX exam_created_by_id_b3f5dca0 ON public.exam USING btree (created_by_id);


--
-- Name: exam_paper_exam_id_c417303e; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX exam_paper_exam_id_c417303e ON public.exam_paper USING btree (exam_id);


--
-- Name: exam_paper_paper_id_1510eb97; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX exam_paper_paper_id_1510eb97 ON public.exam_paper USING btree (paper_id);


--
-- Name: oi_contest_rank_contest_id_171fcdaf; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX oi_contest_rank_contest_id_171fcdaf ON public.oi_contest_rank USING btree (contest_id);


--
-- Name: oi_contest_rank_user_id_0ba36852; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX oi_contest_rank_user_id_0ba36852 ON public.oi_contest_rank USING btree (user_id);


--
-- Name: problem__id_919b1d80; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX problem__id_919b1d80 ON public.problem USING btree (_id);


--
-- Name: problem_contest_id_328e013a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX problem_contest_id_328e013a ON public.problem USING btree (contest_id);


--
-- Name: problem_created_by_id_cb362143; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX problem_created_by_id_cb362143 ON public.problem USING btree (created_by_id);


--
-- Name: problem_solution_author_id_6c51ec30; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX problem_solution_author_id_6c51ec30 ON public.problem_solution USING btree (author_id);


--
-- Name: problem_solution_problem_id_bfddf58b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX problem_solution_problem_id_bfddf58b ON public.problem_solution USING btree (problem_id);


--
-- Name: problem_tags_problem_id_866ecb8d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX problem_tags_problem_id_866ecb8d ON public.problem_tags USING btree (problem_id);


--
-- Name: problem_tags_problemtag_id_72d20571; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX problem_tags_problemtag_id_72d20571 ON public.problem_tags USING btree (problemtag_id);


--
-- Name: public_exercise_created_by_id_22cd3282; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX public_exercise_created_by_id_22cd3282 ON public.public_exercise USING btree (created_by_id);


--
-- Name: public_exercise_problem_exercise_id_0008421d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX public_exercise_problem_exercise_id_0008421d ON public.public_exercise_problem USING btree (exercise_id);


--
-- Name: public_exercise_problem_problem_id_d4ae5f48; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX public_exercise_problem_problem_id_d4ae5f48 ON public.public_exercise_problem USING btree (problem_id);


--
-- Name: public_exercise_problem_section_id_cdca8f45; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX public_exercise_problem_section_id_cdca8f45 ON public.public_exercise_problem USING btree (section_id);


--
-- Name: public_exercise_section_exercise_id_1164fa3d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX public_exercise_section_exercise_id_1164fa3d ON public.public_exercise_section USING btree (exercise_id);


--
-- Name: solution_comment_solution_id_99691825; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX solution_comment_solution_id_99691825 ON public.solution_comment USING btree (solution_id);


--
-- Name: solution_comment_user_id_358e3bfe; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX solution_comment_user_id_358e3bfe ON public.solution_comment USING btree (user_id);


--
-- Name: solution_like_solution_id_e1a1264d; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX solution_like_solution_id_e1a1264d ON public.solution_like USING btree (solution_id);


--
-- Name: solution_like_user_id_51a0da1b; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX solution_like_user_id_51a0da1b ON public.solution_like USING btree (user_id);


--
-- Name: submission_contest_id_775716d5; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX submission_contest_id_775716d5 ON public.submission USING btree (contest_id);


--
-- Name: submission_exercise_id_422001cb; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX submission_exercise_id_422001cb ON public.submission USING btree (exercise_id);


--
-- Name: submission_problem_id_76847b55; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX submission_problem_id_76847b55 ON public.submission USING btree (problem_id);


--
-- Name: submission_result_37e2f67a; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX submission_result_37e2f67a ON public.submission USING btree (result);


--
-- Name: submission_user_id_3779a8c1; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX submission_user_id_3779a8c1 ON public.submission USING btree (user_id);


--
-- Name: acm_contest_rank acm_contest_rank_contest_id_21030ccd_fk_contest_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.acm_contest_rank
    ADD CONSTRAINT acm_contest_rank_contest_id_21030ccd_fk_contest_id FOREIGN KEY (contest_id) REFERENCES public.contest(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: acm_contest_rank acm_contest_rank_user_id_40391ab2_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.acm_contest_rank
    ADD CONSTRAINT acm_contest_rank_user_id_40391ab2_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: announcement announcement_created_by_id_359ccf50_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.announcement
    ADD CONSTRAINT announcement_created_by_id_359ccf50_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: article_comment article_comment_article_id_4fa145bf_fk_article_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_comment
    ADD CONSTRAINT article_comment_article_id_4fa145bf_fk_article_id FOREIGN KEY (article_id) REFERENCES public.article(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: article_comment article_comment_user_id_8d360365_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_comment
    ADD CONSTRAINT article_comment_user_id_8d360365_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: article article_created_by_id_e2143df5_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article
    ADD CONSTRAINT article_created_by_id_e2143df5_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: article_favorite article_favorite_article_id_e4311aac_fk_article_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_favorite
    ADD CONSTRAINT article_favorite_article_id_e4311aac_fk_article_id FOREIGN KEY (article_id) REFERENCES public.article(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: article_favorite article_favorite_user_id_1b5303f5_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_favorite
    ADD CONSTRAINT article_favorite_user_id_1b5303f5_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: article_like article_like_article_id_118b94bf_fk_article_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_like
    ADD CONSTRAINT article_like_article_id_118b94bf_fk_article_id FOREIGN KEY (article_id) REFERENCES public.article(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: article_like article_like_user_id_acd91e57_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.article_like
    ADD CONSTRAINT article_like_user_id_acd91e57_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissio_permission_id_84c5c92e_fk_auth_perm; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissio_permission_id_84c5c92e_fk_auth_perm FOREIGN KEY (permission_id) REFERENCES public.auth_permission(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_group_permissions auth_group_permissions_group_id_b120cbf9_fk_auth_group_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_group_permissions
    ADD CONSTRAINT auth_group_permissions_group_id_b120cbf9_fk_auth_group_id FOREIGN KEY (group_id) REFERENCES public.auth_group(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: auth_permission auth_permission_content_type_id_2f476e4b_fk_django_co; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.auth_permission
    ADD CONSTRAINT auth_permission_content_type_id_2f476e4b_fk_django_co FOREIGN KEY (content_type_id) REFERENCES public.django_content_type(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: brain_game_score brain_game_score_user_id_414abaab_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.brain_game_score
    ADD CONSTRAINT brain_game_score_user_id_414abaab_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_exercise class_exercise_class_info_id_3f2edd83_fk_class_info_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise
    ADD CONSTRAINT class_exercise_class_info_id_3f2edd83_fk_class_info_id FOREIGN KEY (class_info_id) REFERENCES public.class_info(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_exercise class_exercise_created_by_id_0505cee5_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise
    ADD CONSTRAINT class_exercise_created_by_id_0505cee5_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_exercise_paper class_exercise_paper_exercise_id_827a7778_fk_class_exercise_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_paper
    ADD CONSTRAINT class_exercise_paper_exercise_id_827a7778_fk_class_exercise_id FOREIGN KEY (exercise_id) REFERENCES public.class_exercise(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_exercise_paper class_exercise_paper_paper_id_a0fd0e42_fk_class_paper_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_paper
    ADD CONSTRAINT class_exercise_paper_paper_id_a0fd0e42_fk_class_paper_id FOREIGN KEY (paper_id) REFERENCES public.class_paper(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_exercise_problem class_exercise_probl_exercise_id_3908f8dc_fk_class_exe; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_problem
    ADD CONSTRAINT class_exercise_probl_exercise_id_3908f8dc_fk_class_exe FOREIGN KEY (exercise_id) REFERENCES public.class_exercise(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_exercise_problem class_exercise_problem_problem_id_957cab30_fk_problem_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_exercise_problem
    ADD CONSTRAINT class_exercise_problem_problem_id_957cab30_fk_problem_id FOREIGN KEY (problem_id) REFERENCES public.problem(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_info class_info_created_by_id_b262f550_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_info
    ADD CONSTRAINT class_info_created_by_id_b262f550_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_invitation class_invitation_class_info_id_cb90f193_fk_class_info_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_invitation
    ADD CONSTRAINT class_invitation_class_info_id_cb90f193_fk_class_info_id FOREIGN KEY (class_info_id) REFERENCES public.class_info(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_invitation class_invitation_invited_by_id_d6d35405_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_invitation
    ADD CONSTRAINT class_invitation_invited_by_id_d6d35405_fk_user_id FOREIGN KEY (invited_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_invitation class_invitation_user_id_6bb68960_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_invitation
    ADD CONSTRAINT class_invitation_user_id_6bb68960_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_member class_member_class_info_id_63ddffee_fk_class_info_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_member
    ADD CONSTRAINT class_member_class_info_id_63ddffee_fk_class_info_id FOREIGN KEY (class_info_id) REFERENCES public.class_info(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_member class_member_user_id_f6f843c8_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_member
    ADD CONSTRAINT class_member_user_id_f6f843c8_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_package_submission class_package_submis_exercise_id_2d7dee6c_fk_class_exe; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_package_submission
    ADD CONSTRAINT class_package_submis_exercise_id_2d7dee6c_fk_class_exe FOREIGN KEY (exercise_id) REFERENCES public.class_exercise(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_package_submission class_package_submission_user_id_200775d2_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_package_submission
    ADD CONSTRAINT class_package_submission_user_id_200775d2_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper class_paper_category_id_665dc764_fk_paper_category_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper
    ADD CONSTRAINT class_paper_category_id_665dc764_fk_paper_category_id FOREIGN KEY (category_id) REFERENCES public.paper_category(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper class_paper_class_info_id_88ea6da5_fk_class_info_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper
    ADD CONSTRAINT class_paper_class_info_id_88ea6da5_fk_class_info_id FOREIGN KEY (class_info_id) REFERENCES public.class_info(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper class_paper_created_by_id_fcd69da6_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper
    ADD CONSTRAINT class_paper_created_by_id_fcd69da6_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper_question class_paper_question_paper_id_6e91f54d_fk_class_paper_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_question
    ADD CONSTRAINT class_paper_question_paper_id_6e91f54d_fk_class_paper_id FOREIGN KEY (paper_id) REFERENCES public.class_paper(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper_submission class_paper_submission_contest_id_d91db264_fk_contest_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_submission
    ADD CONSTRAINT class_paper_submission_contest_id_d91db264_fk_contest_id FOREIGN KEY (contest_id) REFERENCES public.contest(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper_submission class_paper_submission_exam_id_76d7cd77_fk_exam_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_submission
    ADD CONSTRAINT class_paper_submission_exam_id_76d7cd77_fk_exam_id FOREIGN KEY (exam_id) REFERENCES public.exam(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper_submission class_paper_submission_paper_id_dbf84a24_fk_class_paper_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_submission
    ADD CONSTRAINT class_paper_submission_paper_id_dbf84a24_fk_class_paper_id FOREIGN KEY (paper_id) REFERENCES public.class_paper(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: class_paper_submission class_paper_submission_user_id_3fa6165e_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.class_paper_submission
    ADD CONSTRAINT class_paper_submission_user_id_3fa6165e_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: contest_announcement contest_announcement_contest_id_a8cb419f_fk_contest_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_announcement
    ADD CONSTRAINT contest_announcement_contest_id_a8cb419f_fk_contest_id FOREIGN KEY (contest_id) REFERENCES public.contest(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: contest_announcement contest_announcement_created_by_id_469a14ce_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_announcement
    ADD CONSTRAINT contest_announcement_created_by_id_469a14ce_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: contest contest_created_by_id_a763ca7e_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest
    ADD CONSTRAINT contest_created_by_id_a763ca7e_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: contest_paper contest_paper_contest_id_1e836de7_fk_contest_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_paper
    ADD CONSTRAINT contest_paper_contest_id_1e836de7_fk_contest_id FOREIGN KEY (contest_id) REFERENCES public.contest(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: contest_paper contest_paper_paper_id_30ebabd1_fk_class_paper_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contest_paper
    ADD CONSTRAINT contest_paper_paper_id_30ebabd1_fk_class_paper_id FOREIGN KEY (paper_id) REFERENCES public.class_paper(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: exam exam_created_by_id_b3f5dca0_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.exam
    ADD CONSTRAINT exam_created_by_id_b3f5dca0_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: exam_paper exam_paper_exam_id_c417303e_fk_exam_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.exam_paper
    ADD CONSTRAINT exam_paper_exam_id_c417303e_fk_exam_id FOREIGN KEY (exam_id) REFERENCES public.exam(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: exam_paper exam_paper_paper_id_1510eb97_fk_class_paper_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.exam_paper
    ADD CONSTRAINT exam_paper_paper_id_1510eb97_fk_class_paper_id FOREIGN KEY (paper_id) REFERENCES public.class_paper(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: oi_contest_rank oi_contest_rank_contest_id_171fcdaf_fk_contest_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.oi_contest_rank
    ADD CONSTRAINT oi_contest_rank_contest_id_171fcdaf_fk_contest_id FOREIGN KEY (contest_id) REFERENCES public.contest(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: oi_contest_rank oi_contest_rank_user_id_0ba36852_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.oi_contest_rank
    ADD CONSTRAINT oi_contest_rank_user_id_0ba36852_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: problem problem_contest_id_328e013a_fk_contest_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem
    ADD CONSTRAINT problem_contest_id_328e013a_fk_contest_id FOREIGN KEY (contest_id) REFERENCES public.contest(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: problem problem_created_by_id_cb362143_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem
    ADD CONSTRAINT problem_created_by_id_cb362143_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: problem_solution problem_solution_author_id_6c51ec30_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_solution
    ADD CONSTRAINT problem_solution_author_id_6c51ec30_fk_user_id FOREIGN KEY (author_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: problem_solution problem_solution_problem_id_bfddf58b_fk_problem_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_solution
    ADD CONSTRAINT problem_solution_problem_id_bfddf58b_fk_problem_id FOREIGN KEY (problem_id) REFERENCES public.problem(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: problem_tags problem_tags_problem_id_866ecb8d_fk_problem_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_tags
    ADD CONSTRAINT problem_tags_problem_id_866ecb8d_fk_problem_id FOREIGN KEY (problem_id) REFERENCES public.problem(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: problem_tags problem_tags_problemtag_id_72d20571_fk_problem_tag_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.problem_tags
    ADD CONSTRAINT problem_tags_problemtag_id_72d20571_fk_problem_tag_id FOREIGN KEY (problemtag_id) REFERENCES public.problem_tag(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: public_exercise public_exercise_created_by_id_22cd3282_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise
    ADD CONSTRAINT public_exercise_created_by_id_22cd3282_fk_user_id FOREIGN KEY (created_by_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: public_exercise_problem public_exercise_prob_exercise_id_0008421d_fk_public_ex; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_problem
    ADD CONSTRAINT public_exercise_prob_exercise_id_0008421d_fk_public_ex FOREIGN KEY (exercise_id) REFERENCES public.public_exercise(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: public_exercise_problem public_exercise_prob_section_id_cdca8f45_fk_public_ex; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_problem
    ADD CONSTRAINT public_exercise_prob_section_id_cdca8f45_fk_public_ex FOREIGN KEY (section_id) REFERENCES public.public_exercise_section(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: public_exercise_problem public_exercise_problem_problem_id_d4ae5f48_fk_problem_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_problem
    ADD CONSTRAINT public_exercise_problem_problem_id_d4ae5f48_fk_problem_id FOREIGN KEY (problem_id) REFERENCES public.problem(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: public_exercise_section public_exercise_sect_exercise_id_1164fa3d_fk_public_ex; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.public_exercise_section
    ADD CONSTRAINT public_exercise_sect_exercise_id_1164fa3d_fk_public_ex FOREIGN KEY (exercise_id) REFERENCES public.public_exercise(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: solution_comment solution_comment_solution_id_99691825_fk_problem_solution_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_comment
    ADD CONSTRAINT solution_comment_solution_id_99691825_fk_problem_solution_id FOREIGN KEY (solution_id) REFERENCES public.problem_solution(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: solution_comment solution_comment_user_id_358e3bfe_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_comment
    ADD CONSTRAINT solution_comment_user_id_358e3bfe_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: solution_like solution_like_solution_id_e1a1264d_fk_problem_solution_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_like
    ADD CONSTRAINT solution_like_solution_id_e1a1264d_fk_problem_solution_id FOREIGN KEY (solution_id) REFERENCES public.problem_solution(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: solution_like solution_like_user_id_51a0da1b_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.solution_like
    ADD CONSTRAINT solution_like_user_id_51a0da1b_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: submission submission_contest_id_775716d5_fk_contest_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.submission
    ADD CONSTRAINT submission_contest_id_775716d5_fk_contest_id FOREIGN KEY (contest_id) REFERENCES public.contest(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: submission submission_problem_id_76847b55_fk_problem_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.submission
    ADD CONSTRAINT submission_problem_id_76847b55_fk_problem_id FOREIGN KEY (problem_id) REFERENCES public.problem(id) DEFERRABLE INITIALLY DEFERRED;


--
-- Name: user_profile user_profile_user_id_8fdce8e2_fk_user_id; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.user_profile
    ADD CONSTRAINT user_profile_user_id_8fdce8e2_fk_user_id FOREIGN KEY (user_id) REFERENCES public."user"(id) DEFERRABLE INITIALLY DEFERRED;


--
-- PostgreSQL database dump complete
--

