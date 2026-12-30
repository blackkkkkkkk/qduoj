import Vue from 'vue'
import store from '@/store'
import axios from 'axios'

Vue.prototype.$http = axios
axios.defaults.baseURL = '/api'
axios.defaults.xsrfHeaderName = 'X-CSRFToken'
axios.defaults.xsrfCookieName = 'csrftoken'

export default {
  getWebsiteConf (params) {
    return ajax('website', 'get', {
      params
    })
  },
  getUserTitleMap () {
    return ajax('user_title_map', 'get')
  },
  getNotifications () {
    return ajax('notifications', 'get')
  },
  readNotification (id) {
    return ajax('notifications', 'post', {data: {id}})
  },
  readAllNotifications () {
    return ajax('notifications', 'post', {data: {all: true}})
  },
  getAnnouncementList (offset, limit) {
    let params = {
      offset: offset,
      limit: limit
    }
    return ajax('announcement', 'get', {
      params
    })
  },
  login (data) {
    return ajax('login', 'post', {
      data
    })
  },
  checkUsernameOrEmail (username, email) {
    return ajax('check_username_or_email', 'post', {
      data: {
        username,
        email
      }
    })
  },
  // 注册
  register (data) {
    return ajax('register', 'post', {
      data
    })
  },
  logout () {
    return ajax('logout', 'get')
  },
  getCaptcha () {
    return ajax('captcha', 'get')
  },
  getUserInfo (username = undefined) {
    return ajax('profile', 'get', {
      params: {
        username
      }
    })
  },
  updateProfile (profile) {
    return ajax('profile', 'put', {
      data: profile
    })
  },
  getAISettings () {
    return ajax('ai_settings', 'get')
  },
  updateAISettings (data) {
    return ajax('ai_settings', 'put', {data})
  },
  freshDisplayID (userID) {
    return ajax('profile/fresh_display_id', 'get', {
      params: {
        user_id: userID
      }
    })
  },
  twoFactorAuth (method, data) {
    return ajax('two_factor_auth', method, {
      data
    })
  },
  tfaRequiredCheck (username) {
    return ajax('tfa_required', 'post', {
      data: {
        username
      }
    })
  },
  getSessions () {
    return ajax('sessions', 'get')
  },
  deleteSession (sessionKey) {
    return ajax('sessions', 'delete', {
      params: {
        session_key: sessionKey
      }
    })
  },
  applyResetPassword (data) {
    return ajax('apply_reset_password', 'post', {
      data
    })
  },
  resetPassword (data) {
    return ajax('reset_password', 'post', {
      data
    })
  },
  changePassword (data) {
    return ajax('change_password', 'post', {
      data
    })
  },
  changeEmail (data) {
    return ajax('change_email', 'post', {
      data
    })
  },
  getLanguages () {
    return ajax('languages', 'get')
  },
  getProblemTagList () {
    return ajax('problem/tags', 'get')
  },
  getProblemList (offset, limit, searchParams) {
    let params = {
      paging: true,
      offset,
      limit
    }
    Object.keys(searchParams).forEach((element) => {
      if (searchParams[element]) {
        params[element] = searchParams[element]
      }
    })
    return ajax('problem', 'get', {
      params: params
    })
  },
  pickone () {
    return ajax('pickone', 'get')
  },
  getProblem (problemID) {
    return ajax('problem', 'get', {
      params: {
        problem_id: problemID
      }
    })
  },
  getContestList (offset, limit, searchParams) {
    let params = {
      offset,
      limit
    }
    if (searchParams !== undefined) {
      Object.keys(searchParams).forEach((element) => {
        if (searchParams[element]) {
          params[element] = searchParams[element]
        }
      })
    }
    return ajax('contests', 'get', {
      params
    })
  },
  getContest (id) {
    return ajax('contest', 'get', {
      params: {
        id
      }
    })
  },
  getContestAccess (contestID) {
    return ajax('contest/access', 'get', {
      params: {
        contest_id: contestID
      }
    })
  },
  checkContestPassword (contestID, password) {
    return ajax('contest/password', 'post', {
      data: {
        contest_id: contestID,
        password
      }
    })
  },
  getContestAnnouncementList (contestId) {
    return ajax('contest/announcement', 'get', {
      params: {
        contest_id: contestId
      }
    })
  },
  getContestProblemList (contestId) {
    return ajax('contest/problem', 'get', {
      params: {
        contest_id: contestId
      }
    })
  },
  getContestProblem (problemID, contestID) {
    return ajax('contest/problem', 'get', {
      params: {
        contest_id: contestID,
        problem_id: problemID
      }
    })
  },
  submitCode (data) {
    return ajax('submission', 'post', {
      data
    })
  },
  getSubmissionList (offset, limit, params) {
    params.limit = limit
    params.offset = offset
    return ajax('submissions', 'get', {
      params
    })
  },
  getContestSubmissionList (offset, limit, params) {
    params.limit = limit
    params.offset = offset
    return ajax('contest_submissions', 'get', {
      params
    })
  },
  getSubmission (id) {
    return ajax('submission', 'get', {
      params: {
        id
      }
    })
  },
  getSubmissionCase (id, testCase) {
    return ajax('submission/case', 'get', {
      params: {
        id,
        test_case: testCase
      }
    })
  },
  getAIDiagnosis (submissionId) {
    return ajax('submission/ai_diagnosis', 'get', {params: {submission_id: submissionId}})
  },
  createAIDiagnosis (data) {
    return ajax('submission/ai_diagnosis', 'post', {data})
  },
  submissionExists (problemID) {
    return ajax('submission_exists', 'get', {
      params: {
        problem_id: problemID
      }
    })
  },
  submissionRejudge (id) {
    return ajax('admin/submission/rejudge', 'get', {
      params: {
        id
      }
    })
  },
  updateSubmission (data) {
    return ajax('submission', 'put', {
      data
    })
  },
  getUserRank (offset, limit, rule = 'acm') {
    let params = {
      offset,
      limit,
      rule
    }
    return ajax('user_rank', 'get', {
      params
    })
  },

  getRecentUserRank (days = 7, limit = 10) {
    let params = {
      days,
      limit
    }
    return ajax('recent_user_rank', 'get', {
      params
    })
  },
  getContestRank (params) {
    return ajax('contest_rank', 'get', {
      params
    })
  },
  getACMACInfo (params) {
    return ajax('admin/contest/acm_helper', 'get', {
      params
    })
  },
  updateACInfoCheckedStatus (data) {
    return ajax('admin/contest/acm_helper', 'put', {
      data
    })
  },

  // 班级 / 题单
  getMyClasses (params) {
    return ajax('my_classes', 'get', {params})
  },
  getPublicClasses (params) {
    return ajax('public_classes', 'get', {params})
  },
  createClass (data) {
    return ajax('class', 'post', {data})
  },
  getClassDetail (id) {
    return ajax('class', 'get', {params: {id}})
  },
  updateClass (data) {
    return ajax('class', 'put', {data})
  },
  deleteClass (id) {
    return ajax('class', 'delete', {params: {id}})
  },
  joinClass (data) {
    return ajax('class/join', 'post', {data})
  },
  leaveClass (classId) {
    return ajax('class/leave', 'delete', {params: {class_id: classId}})
  },
  getClassMembers (classId) {
    return ajax('class/members', 'get', {params: {class_id: classId}})
  },
  addClassMembers (data) {
    return ajax('class/member', 'post', {data})
  },
  updateClassMember (data) {
    return ajax('class/member/role', 'put', {data})
  },
  removeClassMember (classId, userId) {
    return ajax('class/member/remove', 'delete', {params: {class_id: classId, user_id: userId}})
  },
  getClassExercises (classId) {
    return ajax('class/exercises', 'get', {params: {class_id: classId}})
  },
  createExercise (data) {
    return ajax('class/exercise', 'post', {data})
  },
  getExercise (id) {
    return ajax('class/exercise', 'get', {params: {id}})
  },
  updateExercise (data) {
    return ajax('class/exercise', 'put', {data})
  },
  deleteExercise (id) {
    return ajax('class/exercise', 'delete', {params: {id}})
  },
  addExerciseProblem (data) {
    return ajax('class/exercise_problem', 'post', {data})
  },
  batchAddExerciseProblems (data) {
    return ajax('class/exercise_problem/batch', 'post', {data})
  },
  setExerciseBundle (data) {
    return ajax('class/exercise_problem/bundle', 'put', {data})
  },
  updateExerciseProblems (data) {
    return ajax('class/exercise_problem', 'put', {data})
  },
  removeExerciseProblem (exerciseId, problemId) {
    return ajax('class/exercise_problem', 'delete', {params: {exercise_id: exerciseId, problem_id: problemId}})
  },
  getExerciseProgress (exerciseId) {
    return ajax('class/exercise_progress', 'get', {params: {exercise_id: exerciseId}})
  },
  getExerciseSubmissions (params) {
    return ajax('class/exercise_submissions', 'get', {params})
  },
  getExercisePaperSubmissions (params) {
    return ajax('class/exercise_paper_submissions', 'get', {params})
  },
  getExerciseSubmission (exerciseId, id) {
    return ajax('class/exercise_submission', 'get', {params: {exercise_id: exerciseId, id}})
  },
  getExerciseSubmissionCase (exerciseId, submissionId, testCase) {
    return ajax('class/exercise_submission_case', 'get',
      {params: {exercise_id: exerciseId, submission_id: submissionId, test_case: testCase}})
  },
  getExerciseRank (exerciseId) {
    return ajax('class/exercise_rank', 'get', {params: {exercise_id: exerciseId}})
  },
  getExerciseMessages (exerciseId) {
    return ajax('class/exercise_messages', 'get', {params: {exercise_id: exerciseId}})
  },
  createExerciseMessage (data) {
    return ajax('class/exercise_messages', 'post', {data})
  },
  updateExerciseMessage (data) {
    return ajax('class/exercise_messages', 'put', {data})
  },
  deleteExerciseMessage (id) {
    return ajax('class/exercise_messages', 'delete', {params: {id}})
  },
  getMyPaperSubmissions (params) {
    return ajax('paper_submissions', 'get', {params})
  },
  getPaperSubmissionDetail (id) {
    return ajax('paper_submissions/detail', 'get', {params: {id}})
  },
  moveExercise (id, direction) {
    return ajax('class/exercise_center/order', 'post', {data: {id, direction}})
  },
  moveSection (sectionId, direction) {
    return ajax('class/exercise_center/section/order', 'post', {data: {section_id: sectionId, direction}})
  },
  getExerciseCenterList (tab, keyword) {
    return ajax('class/exercise_center/list', 'get', {params: {tab, keyword}})
  },
  createExerciseCenter (data) {
    return ajax('class/exercise_center', 'post', {data})
  },
  updateExerciseCenter (data) {
    return ajax('class/exercise_center', 'put', {data})
  },
  deleteExerciseCenter (id) {
    return ajax('class/exercise_center', 'delete', {params: {id}})
  },
  getExerciseCenterDetail (id) {
    return ajax('class/exercise_center/detail', 'get', {params: {id}})
  },
  addExerciseCenterProblem (exerciseId, ids, sectionId) {
    return ajax('class/exercise_center/problem', 'post',
      {data: {exercise_id: exerciseId, ids, section_id: sectionId}})
  },
  removeExerciseCenterProblem (exerciseId, problemId) {
    return ajax('class/exercise_center/problem', 'delete',
      {params: {exercise_id: exerciseId, problem_id: problemId}})
  },
  createExerciseCenterSection (exerciseId, name) {
    return ajax('class/exercise_center/section', 'post',
      {data: {exercise_id: exerciseId, name}})
  },
  updateExerciseCenterSection (id, name) {
    return ajax('class/exercise_center/section', 'put', {data: {id, name}})
  },
  deleteExerciseCenterSection (id) {
    return ajax('class/exercise_center/section', 'delete', {params: {id}})
  },
  setExerciseCenterProblemSection (exerciseId, problemId, sectionId) {
    return ajax('class/exercise_center/problem/section', 'put',
      {data: {exercise_id: exerciseId, problem_id: problemId, section_id: sectionId}})
  },
  submitExercisePackage (exerciseId, file) {
    const formData = new FormData()
    formData.append('exercise_id', exerciseId)
    formData.append('file', file)
    return ajax('class/exercise_package', 'post', {data: formData})
  },
  gradeExercisePackage (exerciseId, packageId) {
    return ajax('class/exercise_package/grade', 'post',
      {data: {exercise_id: exerciseId, package_id: packageId}})
  },
  deleteExercisePackage (id) {
    return ajax('class/exercise_package', 'delete', {params: {id}})
  },
  getExercisePackageSubmissions (exerciseId) {
    return ajax('class/exercise_package', 'get', {params: {exercise_id: exerciseId}})
  },
  getSolutionList (params) {
    return ajax('solutions', 'get', {params})
  },
  getSolution (id) {
    return ajax('solution', 'get', {params: {id}})
  },
  createSolution (data) {
    return ajax('solution', 'post', {data})
  },
  updateSolution (data) {
    return ajax('solution', 'put', {data})
  },
  deleteSolution (id) {
    return ajax('solution', 'delete', {params: {id}})
  },
  likeSolution (id) {
    return ajax('solution/like', 'post', {data: {id}})
  },
  createSolutionComment (data) {
    return ajax('solution/comment', 'post', {data})
  },
  deleteSolutionComment (id) {
    return ajax('solution/comment', 'delete', {params: {id}})
  },
  getSolutionPermission () {
    return ajax('solution/permission', 'get')
  },
  setMemberSolutionPermission (data) {
    return ajax('class/member/solution_permission', 'post', {data})
  },
  searchClassProblems (params) {
    return ajax('class/problem_selector', 'get', {params})
  },
  getClassInvitations (params) {
    return ajax('class/invitations', 'get', {params})
  },
  acceptClassInvitation (id) {
    return ajax('class/invitation/accept', 'post', {data: {id}})
  },
  rejectClassInvitation (id) {
    return ajax('class/invitation/reject', 'post', {data: {id}})
  },
  cancelClassInvitation (id) {
    return ajax('class/invitation', 'delete', {params: {id}})
  },
  getArticles (params) {
    return ajax('articles', 'get', {params})
  },
  likeArticle (articleId) {
    return ajax('article/like', 'post', {data: {article_id: articleId}})
  },
  favoriteArticle (articleId) {
    return ajax('article/favorite', 'post', {data: {article_id: articleId}})
  },
  getArticleComments (articleId) {
    return ajax('article/comments', 'get', {params: {article_id: articleId}})
  },
  deleteArticleComment (id) {
    return ajax('article/comments', 'delete', {params: {id}})
  },
  postArticleComment (articleId, content) {
    return ajax('article/comments', 'post', {data: {article_id: articleId, content}})
  },
  createArticle (data) {
    return ajax('article/publish', 'post', {data})
  },
  updateOwnArticle (data) {
    return ajax('article/publish', 'put', {data})
  },
  deleteOwnArticle (id) {
    return ajax('article', 'delete', {params: {id}})
  },
  requestArticlePublic (articleId) {
    return ajax('article/public_request', 'post', {data: {article_id: articleId}})
  },
  getArticleCategories () {
    return ajax('article_categories', 'get')
  },
  getArticle (id) {
    return ajax('article', 'get', {params: {id}})
  },
  getPaperRecords (paperId) {
    return ajax('paper_records', 'get', {params: {paper_id: paperId}})
  },
  getFreePapers (params) {
    return ajax('free_papers', 'get', {params})
  },
  getExams (params) {
    return ajax('exams', 'get', {params})
  },
  getExam (id) {
    return ajax('exam', 'get', {params: {id}})
  },
  getClassPapers (classId) {
    return ajax('class/papers', 'get', {params: {class_id: classId}})
  },
  createClassPaper (data) {
    return ajax('class/paper', 'post', {data})
  },
  getClassPaper (id, exerciseId, contestId, examId) {
    return ajax('class/paper', 'get',
      {params: {id, exercise_id: exerciseId, contest_id: contestId, exam_id: examId}})
  },
  updateClassPaper (data) {
    return ajax('class/paper', 'put', {data})
  },
  deleteClassPaper (id) {
    return ajax('class/paper', 'delete', {params: {id}})
  },
  addPaperQuestion (data) {
    return ajax('class/paper/question', 'post', {data})
  },
  updatePaperQuestion (data) {
    return ajax('class/paper/question', 'put', {data})
  },
  deletePaperQuestion (id) {
    return ajax('class/paper/question', 'delete', {params: {id}})
  },
  getContestPaperSubmissions (paperId, contestId) {
    return ajax('class/paper/submissions', 'get',
      {params: {paper_id: paperId, contest_id: contestId}})
  },
  unlockPaperSubmission (paperId, userId, contestId) {
    return ajax('class/paper/unlock', 'post',
      {data: {paper_id: paperId, user_id: userId, contest_id: contestId}})
  },
  submitPaper (data) {
    return ajax('class/paper/submit', 'post', {data})
  },
  getPaperSubmissions (paperId, exerciseId) {
    return ajax('class/paper/submissions', 'get',
      {params: {paper_id: paperId, exercise_id: exerciseId}})
  },
  getExercisePaperSelector (params) {
    return ajax('class/paper_selector', 'get', {params})
  },
  getPaperCategories () {
    return ajax('class/paper_categories', 'get')
  },
  addExercisePaper (data) {
    return ajax('class/exercise_paper', 'post', {data})
  },
  removeExercisePaper (exerciseId, paperId) {
    return ajax('class/exercise_paper', 'delete',
      {params: {exercise_id: exerciseId, paper_id: paperId}})
  }
}

/**
 * @param url
 * @param method get|post|put|delete...
 * @param params like queryString. if a url is index?a=1&b=2, params = {a: '1', b: '2'}
 * @param data post data, use for method put|post
 * @returns {Promise}
 */
function ajax (url, method, options) {
  if (options !== undefined) {
    var {params = {}, data = {}} = options
  } else {
    params = data = {}
  }
  return new Promise((resolve, reject) => {
    axios({
      url,
      method,
      params,
      data
    }).then(res => {
      // API正常返回(status=20x), 是否错误通过有无error判断
      if (res.data.error !== null) {
        Vue.prototype.$error(res.data.data)
        reject(res)
        // 若后端返回为登录，则为session失效，应退出当前登录用户
        if (res.data.data.startsWith('Please login')) {
          store.dispatch('changeModalStatus', {'mode': 'login', 'visible': true})
        }
      } else {
        resolve(res)
        // if (method !== 'get') {
        //   Vue.prototype.$success('Succeeded')
        // }
      }
    }, res => {
      // API请求异常，一般为Server error 或 network error
      reject(res)
      Vue.prototype.$error(res.data.data)
    })
  })
}
