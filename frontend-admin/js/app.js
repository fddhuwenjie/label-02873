// Docker 部署时 nginx 会代理 /api 到后端；本地开发可改为 'http://localhost:5001/api'
const API_BASE = '/api';

const { createApp, ref, reactive, onMounted, nextTick, shallowRef } = Vue;

const app = createApp({
    setup() {
        const isLoggedIn = ref(false);
        const currentUser = ref({});
        const activeMenu = ref('dashboard');
        const loading = ref(false);
        const loginLoading = ref(false);

        // 图标
        const UserIcon = shallowRef(ElementPlusIconsVue.User);
        const LockIcon = shallowRef(ElementPlusIconsVue.Lock);

        const menuTitles = { 
            dashboard: '首页', 
            students: '学生管理', 
            courses: '课程管理', 
            grades: '成绩管理', 
            statistics: '统计分析' 
        };

        const loginForm = reactive({ username: '', password: '' });
        const loginRules = {
            username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
            password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
        };
        const loginFormRef = ref(null);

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

        const majors = ['计算机科学与技术', '软件工程', '信息安全', '人工智能', '数据科学', '网络工程', '物联网工程', '电子信息工程'];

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

        const courseDialogVisible = ref(false);
        const courseForm = reactive({ id: null, course_no: '', name: '', credit: 3, hours: 48, teacher: '', description: '' });
        const courseFormRef = ref(null);
        const courseRules = {
            course_no: [{ required: true, message: '请输入课程编号', trigger: 'blur' }],
            name: [{ required: true, message: '请输入课程名称', trigger: 'blur' }],
            credit: [{ required: true, message: '请输入学分', trigger: 'blur' }]
        };

        const gradeDialogVisible = ref(false);
        const gradeForm = reactive({ id: null, student_id: null, course_id: null, score: 0, semester: '', exam_date: '' });
        const gradeFormRef = ref(null);
        const gradeFilter = reactive({ student_id: null, course_id: null });
        const gradeRules = {
            student_id: [{ required: true, message: '请选择学生', trigger: 'change' }],
            course_id: [{ required: true, message: '请选择课程', trigger: 'change' }],
            score: [{ required: true, message: '请输入成绩', trigger: 'blur' }]
        };

        const api = axios.create({
            baseURL: API_BASE,
            timeout: 15000
        });
        api.interceptors.request.use(config => {
            const token = localStorage.getItem('token');
            if (token) config.headers.Authorization = 'Bearer ' + token;
            return config;
        });
        api.interceptors.response.use(
            res => res,
            err => {
                if (err.response && err.response.status === 401) { handleLogout(); }
                else if (err.code === 'ECONNABORTED' || err.message?.includes('timeout')) {
                    ElementPlus.ElMessage.error('请求超时，请检查网络或后端服务是否正常');
                } else if (err.message === 'Network Error' || !err.response) {
                    ElementPlus.ElMessage.error('无法连接后端服务，请确认服务已启动');
                }
                return Promise.reject(err);
            }
        );

        const handleLogin = async () => {
            try {
                await loginFormRef.value.validate();
                loginLoading.value = true;
                const res = await api.post('/auth/login', loginForm);
                localStorage.setItem('token', res.data.data.token);
                currentUser.value = res.data.data.user;
                isLoggedIn.value = true;
                await nextTick();
                loadDashboard();
            } catch (e) {
                if (e.response) ElementPlus.ElMessage.error(e.response.data.message || '登录失败');
            } finally {
                loginLoading.value = false;
            }
        };

        const handleLogout = () => {
            localStorage.removeItem('token');
            isLoggedIn.value = false;
            currentUser.value = {};
        };

        const checkAuth = async () => {
            const token = localStorage.getItem('token');
            if (token) {
                try {
                    const res = await api.get('/auth/profile');
                    currentUser.value = res.data.data;
                    isLoggedIn.value = true;
                    await nextTick();
                    loadDashboard();
                } catch (e) {
                    handleLogout();
                    if (e.code !== 'ECONNABORTED' && e.message !== 'Network Error') {
                        ElementPlus.ElMessage.warning('登录已过期，请重新登录');
                    }
                }
            }
        };

        const handleMenuSelect = (index) => {
            activeMenu.value = index;
            if (index === 'dashboard') loadDashboard();
            else if (index === 'students') loadStudents();
            else if (index === 'courses') loadCourses();
            else if (index === 'grades') { loadAllStudents(); loadAllCourses(); loadGrades(); }
            else if (index === 'statistics') loadStatistics();
        };

        const loadDashboard = async () => {
            loading.value = true;
            try {
                const [overview, dist, courseStats, ranking] = await Promise.all([
                    api.get('/statistics/overview'),
                    api.get('/statistics/score-distribution'),
                    api.get('/statistics/course-statistics'),
                    api.get('/statistics/student-ranking?limit=10')
                ]);
                stats.studentCount = overview.data.data.student_count;
                stats.courseCount = overview.data.data.course_count;
                stats.gradeCount = overview.data.data.grade_count;
                stats.avgScore = overview.data.data.avg_score || 0;
                topStudents.value = ranking.data.data;
                await nextTick();
                renderGradeDistChart(dist.data.data);
                renderCourseAvgChart(courseStats.data.data);
            } catch (e) {
                console.error(e);
                ElementPlus.ElMessage.error('加载数据失败');
            } finally {
                loading.value = false;
            }
        };

        const renderGradeDistChart = (data) => {
            const el = document.getElementById('gradeDistChart');
            if (!el) return;
            const chart = echarts.init(el);
            const pieData = [
                { value: data['优秀(90-100)'] || 0, name: '优秀(90-100)', itemStyle: { color: '#67C23A' } },
                { value: data['良好(80-89)'] || 0, name: '良好(80-89)', itemStyle: { color: '#409EFF' } },
                { value: data['中等(70-79)'] || 0, name: '中等(70-79)', itemStyle: { color: '#E6A23C' } },
                { value: data['及格(60-69)'] || 0, name: '及格(60-69)', itemStyle: { color: '#909399' } },
                { value: data['不及格(<60)'] || 0, name: '不及格(<60)', itemStyle: { color: '#F56C6C' } }
            ];
            chart.setOption({
                tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
                legend: { bottom: 0 },
                series: [{ type: 'pie', radius: ['40%', '70%'], data: pieData, label: { show: false } }]
            });
        };

        const renderCourseAvgChart = (data) => {
            const el = document.getElementById('courseAvgChart');
            if (!el) return;
            const chart = echarts.init(el);
            chart.setOption({
                tooltip: { trigger: 'axis' },
                grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
                xAxis: { type: 'value', max: 100 },
                yAxis: { type: 'category', data: data.map(d => d.course_name) },
                series: [{ type: 'bar', data: data.map(d => d.avg_score || 0), itemStyle: { color: '#409EFF', borderRadius: [0, 4, 4, 0] } }]
            });
        };

        // 学生管理
        const loadStudents = async () => {
            loading.value = true;
            try {
                const res = await api.get('/students', { params: { page: studentPage.value, per_page: 10, search: studentSearch.value } });
                students.value = res.data.data.items;
                studentTotal.value = res.data.data.total;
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
                if (studentForm.id) await api.put('/students/' + studentForm.id, studentForm);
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
                await ElementPlus.ElMessageBox.confirm('确定要删除该学生吗？删除后无法恢复。', '删除确认', { 
                    confirmButtonText: '确定删除',
                    cancelButtonText: '取消',
                    type: 'warning'
                });
                await api.delete('/students/' + id);
                loadStudents();
                ElementPlus.ElMessage.success('删除成功');
            } catch (e) {
                if (e !== 'cancel' && e.response) {
                    ElementPlus.ElMessage.error(e.response.data.message || '删除失败');
                }
            }
        };

        // 课程管理
        const loadCourses = async () => {
            loading.value = true;
            try {
                const res = await api.get('/courses');
                courses.value = res.data.data.items || res.data.data;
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
                if (courseForm.id) await api.put('/courses/' + courseForm.id, courseForm);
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
                await ElementPlus.ElMessageBox.confirm('确定要删除该课程吗？删除后无法恢复。', '删除确认', { 
                    confirmButtonText: '确定删除',
                    cancelButtonText: '取消',
                    type: 'warning'
                });
                await api.delete('/courses/' + id);
                loadCourses();
                ElementPlus.ElMessage.success('删除成功');
            } catch (e) {
                if (e !== 'cancel' && e.response) {
                    ElementPlus.ElMessage.error(e.response.data.message || '删除失败');
                }
            }
        };

        // 成绩管理
        const loadAllStudents = async () => { 
            try {
                const res = await api.get('/students?per_page=1000'); 
                allStudents.value = res.data.data.items; 
            } catch(e) { console.error(e); }
        };
        const loadAllCourses = async () => { 
            try {
                const res = await api.get('/courses'); 
                allCourses.value = res.data.data.items || res.data.data; 
            } catch(e) { console.error(e); }
        };
        const loadGrades = async () => {
            loading.value = true;
            try {
                const params = {};
                if (gradeFilter.student_id) params.student_id = gradeFilter.student_id;
                if (gradeFilter.course_id) params.course_id = gradeFilter.course_id;
                const res = await api.get('/grades', { params: params });
                grades.value = res.data.data.items || res.data.data;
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
                if (gradeForm.id) await api.put('/grades/' + gradeForm.id, gradeForm);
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
                await ElementPlus.ElMessageBox.confirm('确定要删除该成绩记录吗？', '删除确认', { 
                    confirmButtonText: '确定删除',
                    cancelButtonText: '取消',
                    type: 'warning'
                });
                await api.delete('/grades/' + id);
                loadGrades();
                ElementPlus.ElMessage.success('删除成功');
            } catch (e) {
                if (e !== 'cancel' && e.response) {
                    ElementPlus.ElMessage.error(e.response.data.message || '删除失败');
                }
            }
        };

        // 统计分析
        const loadStatistics = async () => {
            loading.value = true;
            try {
                const [courseStats, classRanking] = await Promise.all([
                    api.get('/statistics/course-statistics'),
                    api.get('/statistics/class-ranking')
                ]);
                await nextTick();
                renderCourseStatsChart(courseStats.data.data);
                renderClassRankingChart(classRanking.data.data);
            } catch (e) {
                console.error(e);
                ElementPlus.ElMessage.error('加载数据失败');
            } finally {
                loading.value = false;
            }
        };

        const renderCourseStatsChart = (data) => {
            const el = document.getElementById('courseStatsChart');
            if (!el) return;
            const chart = echarts.init(el);
            chart.setOption({
                tooltip: { trigger: 'axis' },
                legend: { data: ['平均分', '最高分', '最低分'], top: 0 },
                grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
                xAxis: { type: 'category', data: data.map(d => d.course_name), axisLabel: { rotate: 30 } },
                yAxis: { type: 'value', min: 0, max: 100 },
                series: [
                    { name: '平均分', type: 'bar', data: data.map(d => d.avg_score || 0), itemStyle: { color: '#409EFF' } },
                    { name: '最高分', type: 'line', data: data.map(d => d.max_score), itemStyle: { color: '#67C23A' }, smooth: true },
                    { name: '最低分', type: 'line', data: data.map(d => d.min_score), itemStyle: { color: '#F56C6C' }, smooth: true }
                ]
            });
        };

        const renderClassRankingChart = (data) => {
            const el = document.getElementById('majorStatsChart');
            if (!el) return;
            const chart = echarts.init(el);
            chart.setOption({
                tooltip: { trigger: 'axis' },
                grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
                xAxis: { type: 'category', data: data.map(d => d.class_name), axisLabel: { rotate: 30 } },
                yAxis: { type: 'value', min: 0, max: 100 },
                series: [{ 
                    name: '平均分', 
                    type: 'bar', 
                    data: data.map(d => d.avg_score || 0), 
                    itemStyle: { 
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: '#67C23A' },
                            { offset: 1, color: '#95d475' }
                        ]),
                        borderRadius: [4, 4, 0, 0]
                    } 
                }]
            });
        };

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
            UserIcon, LockIcon,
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

// 使用中文语言包
app.use(ElementPlus, { locale: ElementPlusLocaleZhCn });

// 注册图标
if (typeof ElementPlusIconsVue !== 'undefined') {
    for (var key in ElementPlusIconsVue) {
        app.component(key, ElementPlusIconsVue[key]);
    }
}

app.mount('#app');
