const API_BASE = 'http://localhost:5001/api';

const { createApp, ref, reactive, onMounted, nextTick, watch } = Vue;

const app = createApp({
    setup() {
        // 状态
        const isLoggedIn = ref(false);
        const currentUser = ref({});
        const activeMenu = ref('dashboard');
        const loading = ref(false);
        const loginLoading = ref(false);

        // 菜单标题
        const menuTitles = { dashboard: '首页', students: '学生管理', courses: '课程管理', grades: '成绩管理', statistics: '统计分析' };

        // 登录表单
        const loginForm = reactive({ username: '', password: '' });
        const loginRules = {
            username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
            password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
        };
        const loginFormRef = ref(null);

        // 数据
        const stats = reactive({ studentCount: 0, courseCount: 0, gradeCount: 0, avgScore: 0 });
        const topStudents = ref([]);
        const students = ref([]);
        const studentTotal = ref(0);
        const studentPage = ref(1);
        const studentSearch = ref('');
        const courses = ref([]);
        const grades = ref([]);
        const allStudents = ref([]);
        const allCourses = ref([]);

        // 专业列表
        const majors = ['计算机科学与技术', '软件工程', '信息安全', '人工智能', '数据科学', '网络工程', '物联网工程', '电子信息工程'];

        // 学生表单
        const studentDialogVisible = ref(false);
        const studentForm = reactive({ id: null, student_no: '', name: '', gender: '男', birth_date: '', major: '', class_name: '', phone: '', email: '' });
        const studentFormRef = ref(null);
        const phoneValidator = (rule, value, callback) => {
            if (value && !/^1[3-9]\d{9}$/.test(value)) callback(new Error('请输入正确的手机号'));
            else callback();
        };
        const emailValidator = (rule, value, callback) => {
            if (value && !/^[\w-]+(\.[\w-]+)*@[\w-]+(\.[\w-]+)+$/.test(value)) callback(new Error('请输入正确的邮箱'));
            else callback();
        };
        const studentRules = {
            student_no: [{ required: true, message: '请输入学号', trigger: 'blur' }],
            name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
            gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
            major: [{ required: true, message: '请选择专业', trigger: 'change' }],
            phone: [{ validator: phoneValidator, trigger: 'blur' }],
            email: [{ validator: emailValidator, trigger: 'blur' }]
        };

        // 课程表单
        const courseDialogVisible = ref(false);
        const courseForm = reactive({ id: null, course_no: '', name: '', credit: 3, hours: 48, teacher: '', description: '' });
        const courseFormRef = ref(null);
        const courseRules = {
            course_no: [{ required: true, message: '请输入课程编号', trigger: 'blur' }],
            name: [{ required: true, message: '请输入课程名称', trigger: 'blur' }],
            credit: [{ required: true, message: '请输入学分', trigger: 'blur' }]
        };

        // 成绩表单
        const gradeDialogVisible = ref(false);
        const gradeForm = reactive({ id: null, student_id: null, course_id: null, score: 0, semester: '', exam_date: '' });
        const gradeFormRef = ref(null);
        const gradeFilter = reactive({ student_id: null, course_id: null });
        const gradeRules = {
            student_id: [{ required: true, message: '请选择学生', trigger: 'change' }],
            course_id: [{ required: true, message: '请选择课程', trigger: 'change' }],
            score: [{ required: true, message: '请输入成绩', trigger: 'blur' }]
        };

        // API 请求
        const api = axios.create({ baseURL: API_BASE });
        api.interceptors.request.use(config => {
            const token = localStorage.getItem('token');
            if (token) config.headers.Authorization = `Bearer ${token}`;
            return config;
        });
        api.interceptors.response.use(res => res, err => {
            if (err.response?.status === 401) { handleLogout(); }
            return Promise.reject(err);
        });

        // 登录
        const handleLogin = async () => {
            try {
                await loginFormRef.value.validate();
                loginLoading.value = true;
                const res = await api.post('/auth/login', loginForm);
                localStorage.setItem('token', res.data.access_token);
                currentUser.value = res.data.user;
                isLoggedIn.value = true;
                loadDashboard();
            } catch (e) {
                if (e.response) ElementPlus.ElMessage.error(e.response.data.message || '登录失败');
            } finally {
                loginLoading.value = false;
            }
        };

        // 登出
        const handleLogout = () => {
            localStorage.removeItem('token');
            isLoggedIn.value = false;
            currentUser.value = {};
        };

        // 检查登录状态
        const checkAuth = async () => {
            const token = localStorage.getItem('token');
            if (token) {
                try {
                    const res = await api.get('/auth/me');
                    currentUser.value = res.data;
                    isLoggedIn.value = true;
                    loadDashboard();
                } catch { handleLogout(); }
            }
        };

        // 菜单切换
        const handleMenuSelect = (index) => {
            activeMenu.value = index;
            if (index === 'dashboard') loadDashboard();
            else if (index === 'students') loadStudents();
            else if (index === 'courses') loadCourses();
            else if (index === 'grades') { loadAllStudents(); loadAllCourses(); loadGrades(); }
            else if (index === 'statistics') loadStatistics();
        };

        // 加载仪表盘
        const loadDashboard = async () => {
            try {
                const [overview, dist, courseAvg, ranking] = await Promise.all([
                    api.get('/statistics/overview'),
                    api.get('/statistics/grade-distribution'),
                    api.get('/statistics/course-average'),
                    api.get('/statistics/student-ranking?limit=10')
                ]);
                stats.studentCount = overview.data.student_count;
                stats.courseCount = overview.data.course_count;
                stats.gradeCount = overview.data.grade_count;
                stats.avgScore = overview.data.average_score?.toFixed(2) || 0;
                topStudents.value = ranking.data;
                await nextTick();
                renderGradeDistChart(dist.data);
                renderCourseAvgChart(courseAvg.data);
            } catch (e) { console.error(e); }
        };

        // 渲染成绩分布图
        const renderGradeDistChart = (data) => {
            const chart = echarts.init(document.getElementById('gradeDistChart'));
            const pieData = [
                { value: data.excellent || 0, name: '优秀(90-100)', itemStyle: { color: '#67C23A' } },
                { value: data.good || 0, name: '良好(80-89)', itemStyle: { color: '#409EFF' } },
                { value: data.medium || 0, name: '中等(70-79)', itemStyle: { color: '#E6A23C' } },
                { value: data.pass || 0, name: '及格(60-69)', itemStyle: { color: '#909399' } },
                { value: data.fail || 0, name: '不及格(<60)', itemStyle: { color: '#F56C6C' } }
            ];
            chart.setOption({
                tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
                legend: { bottom: 0 },
                series: [{ type: 'pie', radius: ['40%', '70%'], data: pieData, label: { show: false } }]
            });
        };

        // 渲染课程平均分图
        const renderCourseAvgChart = (data) => {
            const chart = echarts.init(document.getElementById('courseAvgChart'));
            chart.setOption({
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'value', max: 100 },
                yAxis: { type: 'category', data: data.map(d => d.course_name) },
                series: [{ type: 'bar', data: data.map(d => d.avg_score?.toFixed(1)), itemStyle: { color: '#409EFF' } }]
            });
        };

        // 学生管理
        const loadStudents = async () => {
            loading.value = true;
            try {
                const res = await api.get('/students', { params: { page: studentPage.value, per_page: 10, search: studentSearch.value } });
                students.value = res.data.items;
                studentTotal.value = res.data.total;
            } finally { loading.value = false; }
        };
        const searchStudents = () => { studentPage.value = 1; loadStudents(); };
        const handleStudentPageChange = (page) => { studentPage.value = page; loadStudents(); };
        const showStudentDialog = (row) => {
            if (row) Object.assign(studentForm, row);
            else Object.assign(studentForm, { id: null, student_no: '', name: '', gender: '男', birth_date: '', major: '', class_name: '', phone: '', email: '' });
            studentDialogVisible.value = true;
        };
        const saveStudent = async () => {
            try {
                await studentFormRef.value.validate();
                if (studentForm.id) await api.put(`/students/${studentForm.id}`, studentForm);
                else await api.post('/students', studentForm);
                studentDialogVisible.value = false;
                loadStudents();
                ElementPlus.ElMessage.success('保存成功');
            } catch (e) {
                if (e.response) ElementPlus.ElMessage.error(e.response.data.message || '保存失败');
            }
        };
        const deleteStudent = async (id) => {
            try {
                await ElementPlus.ElMessageBox.confirm('确定删除该学生?', '提示', { type: 'warning' });
                await api.delete(`/students/${id}`);
                loadStudents();
                ElementPlus.ElMessage.success('删除成功');
            } catch {}
        };

        // 课程管理
        const loadCourses = async () => {
            loading.value = true;
            try {
                const res = await api.get('/courses');
                courses.value = res.data.items || res.data;
            } finally { loading.value = false; }
        };
        const showCourseDialog = (row) => {
            if (row) Object.assign(courseForm, row);
            else Object.assign(courseForm, { id: null, course_no: '', name: '', credit: 3, hours: 48, teacher: '', description: '' });
            courseDialogVisible.value = true;
        };
        const saveCourse = async () => {
            try {
                await courseFormRef.value.validate();
                if (courseForm.id) await api.put(`/courses/${courseForm.id}`, courseForm);
                else await api.post('/courses', courseForm);
                courseDialogVisible.value = false;
                loadCourses();
                ElementPlus.ElMessage.success('保存成功');
            } catch (e) {
                if (e.response) ElementPlus.ElMessage.error(e.response.data.message || '保存失败');
            }
        };
        const deleteCourse = async (id) => {
            try {
                await ElementPlus.ElMessageBox.confirm('确定删除该课程?', '提示', { type: 'warning' });
                await api.delete(`/courses/${id}`);
                loadCourses();
                ElementPlus.ElMessage.success('删除成功');
            } catch {}
        };

        // 成绩管理
        const loadAllStudents = async () => { const res = await api.get('/students?per_page=1000'); allStudents.value = res.data.items; };
        const loadAllCourses = async () => { const res = await api.get('/courses'); allCourses.value = res.data.items || res.data; };
        const loadGrades = async () => {
            loading.value = true;
            try {
                const params = {};
                if (gradeFilter.student_id) params.student_id = gradeFilter.student_id;
                if (gradeFilter.course_id) params.course_id = gradeFilter.course_id;
                const res = await api.get('/grades', { params });
                grades.value = res.data.items || res.data;
            } finally { loading.value = false; }
        };
        const showGradeDialog = (row) => {
            if (row) Object.assign(gradeForm, row);
            else Object.assign(gradeForm, { id: null, student_id: null, course_id: null, score: 0, semester: '', exam_date: '' });
            gradeDialogVisible.value = true;
        };
        const saveGrade = async () => {
            try {
                await gradeFormRef.value.validate();
                if (gradeForm.id) await api.put(`/grades/${gradeForm.id}`, gradeForm);
                else await api.post('/grades', gradeForm);
                gradeDialogVisible.value = false;
                loadGrades();
                ElementPlus.ElMessage.success('保存成功');
            } catch (e) {
                if (e.response) ElementPlus.ElMessage.error(e.response.data.message || '保存失败');
            }
        };
        const deleteGrade = async (id) => {
            try {
                await ElementPlus.ElMessageBox.confirm('确定删除该成绩?', '提示', { type: 'warning' });
                await api.delete(`/grades/${id}`);
                loadGrades();
                ElementPlus.ElMessage.success('删除成功');
            } catch {}
        };

        // 统计分析
        const loadStatistics = async () => {
            try {
                const [courseStats, majorStats] = await Promise.all([
                    api.get('/statistics/course-average'),
                    api.get('/statistics/major-average')
                ]);
                await nextTick();
                renderCourseStatsChart(courseStats.data);
                renderMajorStatsChart(majorStats.data);
            } catch (e) { console.error(e); }
        };
        const renderCourseStatsChart = (data) => {
            const chart = echarts.init(document.getElementById('courseStatsChart'));
            chart.setOption({
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: data.map(d => d.course_name), axisLabel: { rotate: 30 } },
                yAxis: { type: 'value', min: 0, max: 100 },
                series: [
                    { name: '平均分', type: 'bar', data: data.map(d => d.avg_score?.toFixed(1)), itemStyle: { color: '#409EFF' } },
                    { name: '最高分', type: 'line', data: data.map(d => d.max_score), itemStyle: { color: '#67C23A' } },
                    { name: '最低分', type: 'line', data: data.map(d => d.min_score), itemStyle: { color: '#F56C6C' } }
                ]
            });
        };
        const renderMajorStatsChart = (data) => {
            const chart = echarts.init(document.getElementById('majorStatsChart'));
            chart.setOption({
                tooltip: { trigger: 'axis' },
                xAxis: { type: 'category', data: data.map(d => d.major), axisLabel: { rotate: 30 } },
                yAxis: { type: 'value', min: 0, max: 100 },
                series: [{ name: '平均分', type: 'bar', data: data.map(d => d.avg_score?.toFixed(1)), itemStyle: { color: '#67C23A' } }]
            });
        };

        // 成绩颜色
        const getScoreClass = (score) => {
            if (score >= 90) return 'score-excellent';
            if (score >= 80) return 'score-good';
            if (score >= 60) return 'score-pass';
            return 'score-fail';
        };

        onMounted(() => { checkAuth(); });

        return {
            isLoggedIn, currentUser, activeMenu, loading, loginLoading, menuTitles,
            loginForm, loginRules, loginFormRef, handleLogin, handleLogout,
            stats, topStudents, handleMenuSelect, getScoreClass,
            students, studentTotal, studentPage, studentSearch, studentDialogVisible, studentForm, studentRules, studentFormRef, majors,
            loadStudents, searchStudents, handleStudentPageChange, showStudentDialog, saveStudent, deleteStudent,
            courses, courseDialogVisible, courseForm, courseRules, courseFormRef,
            showCourseDialog, saveCourse, deleteCourse,
            grades, gradeDialogVisible, gradeForm, gradeRules, gradeFormRef, gradeFilter, allStudents, allCourses,
            showGradeDialog, saveGrade, deleteGrade, loadGrades
        };
    }
});

app.use(ElementPlus);
for (const [key, component] of Object.entries(ElementPlusIconsVue || {})) {
    app.component(key, component);
}
app.mount('#app');
