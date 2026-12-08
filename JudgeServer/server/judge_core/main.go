package main

import (
	"bufio"
	"bytes"
	"crypto/md5"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strconv"
	"strings"
	"sync"
)

// 与 libjudger 的 result 枚举保持一致
const (
	RESULT_SUCCESS       = 0
	RESULT_WRONG_ANSWER  = -1
	RESULT_CPU_TLE       = 1
	RESULT_REAL_TLE      = 2
	RESULT_MLE           = 3
	RESULT_RUNTIME_ERROR = 4
	RESULT_SYSTEM_ERROR  = 5
)

const (
	JUDGER_BIN = "/usr/lib/judger/libjudger.so"
	LOG_PATH   = "/log/judger.log"
)

type CompileConfig struct {
	SrcName        string   `json:"src_name"`
	ExeName        string   `json:"exe_name"`
	CompileCommand string   `json:"compile_command"`
	MaxCpuTime     int      `json:"max_cpu_time"`
	MaxRealTime    int      `json:"max_real_time"`
	MaxMemory      int64    `json:"max_memory"`
	Env            []string `json:"env"`
}

type RunConfig struct {
	Command              string        `json:"command"`
	ExeName              string        `json:"exe_name"`
	SeccompRule          interface{}   `json:"seccomp_rule"`
	Env                  []string      `json:"env"`
	MemoryLimitCheckOnly int           `json:"memory_limit_check_only"`
}

type SpjConfig struct {
	Command     string `json:"command"`
	ExeName     string `json:"exe_name"`
	SeccompRule string `json:"seccomp_rule"`
}

type IOMode struct {
	IOMode string `json:"io_mode"`
	Input  string `json:"input,omitempty"`
	Output string `json:"output,omitempty"`
}

type Request struct {
	Compile       *CompileConfig `json:"compile"`
	Run           RunConfig      `json:"run"`
	Src           string         `json:"src"`
	SubmissionDir string         `json:"submission_dir"`
	TestCaseDir   string         `json:"test_case_dir"`
	MaxCpuTime    int            `json:"max_cpu_time"`
	MaxMemory     int64          `json:"max_memory"`
	SpjExe        string         `json:"spj_exe"`
	SpjConfig     *SpjConfig     `json:"spj_config"`
	IOMode        IOMode         `json:"io_mode"`
	Output        bool           `json:"output"`
	CompilerUID   int            `json:"compiler_uid"`
	CompilerGID   int            `json:"compiler_gid"`
	RunUID        int            `json:"run_uid"`
	RunGID        int            `json:"run_gid"`
	SpjUID        int            `json:"spj_uid"`
	SpjGID        int            `json:"spj_gid"`
}

type TestCaseInfo struct {
	TestCaseNumber int                    `json:"test_case_number"`
	Spj            bool                   `json:"spj"`
	TestCases      map[string]TestCaseItem `json:"test_cases"`
}

type TestCaseItem struct {
	InputName        string `json:"input_name"`
	OutputName       string `json:"output_name"`
	InputSize        int    `json:"input_size"`
	OutputSize       int    `json:"output_size"`
	OutputMd5        string `json:"output_md5"`
	StrippedOutputMd5 string `json:"stripped_output_md5"`
}

type JudgerResult struct {
	CpuTime  int    `json:"cpu_time"`
	RealTime int    `json:"real_time"`
	Memory   int64  `json:"memory"`
	Signal   int    `json:"signal"`
	ExitCode int    `json:"exit_code"`
	Error    int    `json:"error"`
	Result   int    `json:"result"`
}

type CaseResult struct {
	TestCase  string      `json:"test_case"`
	Result    int         `json:"result"`
	CpuTime   int         `json:"cpu_time"`
	RealTime  int         `json:"real_time"`
	Memory    int64       `json:"memory"`
	Signal    int         `json:"signal"`
	ExitCode  int         `json:"exit_code"`
	Error     int         `json:"error"`
	OutputMd5 *string     `json:"output_md5"`
	Output    interface{} `json:"output"`
}

func runJudger(args []string) (*JudgerResult, error) {
	cmd := exec.Command(JUDGER_BIN, args...)
	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = &out
	err := cmd.Run()
	if err != nil {
		// libjudger 以 exit code 0 退出，非 0 说明内部错误
		return nil, fmt.Errorf("judger exec failed: %v, out: %s", err, out.String())
	}
	var res JudgerResult
	if e := json.Unmarshal(out.Bytes(), &res); e != nil {
		return nil, fmt.Errorf("parse judger output: %v, out: %s", e, out.String())
	}
	return &res, nil
}

func formatCommand(cmd string, vars map[string]string) string {
	for k, v := range vars {
		cmd = strings.ReplaceAll(cmd, "{"+k+"}", v)
	}
	return cmd
}

// 编译源码，返回可执行文件路径
func compile(req *Request) (string, error) {
	cc := req.Compile
	srcPath := filepath.Join(req.SubmissionDir, cc.SrcName)
	if err := os.WriteFile(srcPath, []byte(req.Src), 0o400); err != nil {
		return "", fmt.Errorf("write src: %v", err)
	}
	_ = os.Chown(srcPath, req.CompilerUID, 0)

	exePath := filepath.Join(req.SubmissionDir, cc.ExeName)
	compileCmd := formatCommand(cc.CompileCommand, map[string]string{
		"src_path": srcPath,
		"exe_dir":  req.SubmissionDir,
		"exe_path": exePath,
	})
	parts := strings.Fields(compileCmd)
	if len(parts) == 0 {
		return "", fmt.Errorf("empty compile command")
	}
	compilerOut := filepath.Join(req.SubmissionDir, "compiler.out")

	maxCpu := cc.MaxCpuTime
	maxReal := cc.MaxRealTime
	maxMem := cc.MaxMemory
	if maxCpu <= 0 {
		maxCpu = 3000
	}
	if maxReal <= 0 {
		maxReal = 10000
	}
	if maxMem <= 0 {
		maxMem = 256 * 1024 * 1024
	}

	args := []string{
		"--max_cpu_time", strconv.Itoa(maxCpu),
		"--max_real_time", strconv.Itoa(maxReal),
		"--max_memory", strconv.FormatInt(maxMem, 10),
		"--max_stack", strconv.Itoa(128 * 1024 * 1024),
		"--max_output_size", strconv.Itoa(20 * 1024 * 1024),
		"--exe_path", parts[0],
		"--input_path", srcPath,
		"--output_path", compilerOut,
		"--error_path", compilerOut,
		"--log_path", LOG_PATH,
		"--uid", strconv.Itoa(req.CompilerUID),
		"--gid", strconv.Itoa(req.CompilerGID),
	}
	for _, a := range parts[1:] {
		args = append(args, "--args", a)
	}
	env := append([]string{"PATH=" + os.Getenv("PATH")}, cc.Env...)
	for _, e := range env {
		args = append(args, "--env", e)
	}

	res, err := runJudger(args)
	if err != nil {
		return "", err
	}
	if res.Result != RESULT_SUCCESS {
		if data, e := os.ReadFile(compilerOut); e == nil {
			_ = os.Remove(compilerOut)
			if len(strings.TrimSpace(string(data))) > 0 {
				return "", fmt.Errorf("CompileError: %s", string(data))
			}
		}
		return "", fmt.Errorf("CompileError: compiler runtime error: %+v", res)
	}
	_ = os.Remove(compilerOut)
	_ = os.Chown(exePath, req.RunUID, 0)
	_ = os.Chmod(exePath, 0o500)
	return exePath, nil
}

func seccompRuleFor(rule interface{}, ioMode string) string {
	switch v := rule.(type) {
	case string:
		return v
	case map[string]interface{}:
		if s, ok := v[ioMode].(string); ok {
			return s
		}
	}
	return ""
}

// readNormalizedLines 逐行读取并按 OJ 规则归一化：
// 每行去掉行尾空白（等价 Python rstrip()），再去除文件末尾的连续空行。
// 使用 bufio.Scanner 分块读取，超大输出文件不一次性读入内存。
func readNormalizedLines(path string) ([]string, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 1024*1024), 64*1024*1024)
	trimRight := func(s string) string {
		return strings.TrimRightFunc(s, func(r rune) bool {
			return r == ' ' || r == '\t' || r == '\r' || r == '\n' || r == '\v' || r == '\f'
		})
	}
	var lines []string
	for sc.Scan() {
		lines = append(lines, trimRight(sc.Text()))
	}
	if err := sc.Err(); err != nil {
		return nil, err
	}
	for len(lines) > 0 && lines[len(lines)-1] == "" {
		lines = lines[:len(lines)-1]
	}
	return lines, nil
}

func compareOutput(userOutputFile, standardOutputFile string) (string, bool) {
	userData, _ := os.ReadFile(userOutputFile)
	userMd5 := md5.Sum(bytes.TrimRight(userData, "\r\n"))
	md5Hex := hex.EncodeToString(userMd5[:])

	uLines, e1 := readNormalizedLines(userOutputFile)
	if e1 != nil {
		return md5Hex, false
	}
	sLines, e2 := readNormalizedLines(standardOutputFile)
	if e2 != nil {
		return md5Hex, false
	}
	if len(uLines) != len(sLines) {
		return md5Hex, false
	}
	for i := range uLines {
		if uLines[i] != sLines[i] {
			return md5Hex, false
		}
	}
	return md5Hex, true
}

func runSpj(req *Request, inFile, userOutFile string) int {
	cfg := req.SpjConfig
	cmdStr := formatCommand(cfg.Command, map[string]string{
		"exe_path":           req.SpjExe,
		"in_file_path":       inFile,
		"user_out_file_path": userOutFile,
	})
	parts := strings.Fields(cmdStr)
	if len(parts) == 0 {
		return -11 // SPJ_ERROR
	}
	_ = os.Chown(userOutFile, req.SpjUID, 0)
	_ = os.Chmod(userOutFile, 0o740)
	args := []string{
		"--max_cpu_time", strconv.Itoa(req.MaxCpuTime * 3),
		"--max_real_time", strconv.Itoa(req.MaxCpuTime * 9),
		"--max_memory", strconv.FormatInt(req.MaxMemory*3, 10),
		"--max_stack", strconv.Itoa(128 * 1024 * 1024),
		"--max_output_size", strconv.Itoa(1024 * 1024 * 1024),
		"--exe_path", parts[0],
		"--input_path", inFile,
		"--output_path", "/tmp/spj.out",
		"--error_path", "/tmp/spj.out",
		"--log_path", LOG_PATH,
		"--seccomp_rule_name", cfg.SeccompRule,
		"--uid", strconv.Itoa(req.SpjUID),
		"--gid", strconv.Itoa(req.SpjGID),
	}
	for _, a := range parts[1:] {
		args = append(args, "--args", a)
	}
	args = append(args, "--env", "PATH="+os.Getenv("PATH"))

	res, err := runJudger(args)
	if err != nil {
		return -11
	}
	if res.Result == RESULT_SUCCESS || (res.Result == RESULT_RUNTIME_ERROR && (res.ExitCode == 1 || res.ExitCode == -1) && res.Signal == 0) {
		return res.ExitCode
	}
	return -11
}

func judgeOne(req *Request, exePath string, info TestCaseInfo, tcID string, tc TestCaseItem) CaseResult {
	res := CaseResult{TestCase: tcID}
	inFile := filepath.Join(req.TestCaseDir, tc.InputName)

	runCfg := req.Run
	runCmd := formatCommand(runCfg.Command, map[string]string{
		"exe_path":   exePath,
		"exe_dir":    filepath.Dir(exePath),
		"max_memory": strconv.Itoa(int(req.MaxMemory / 1024)),
	})
	parts := strings.Fields(runCmd)
	if len(parts) == 0 {
		res.Result = RESULT_SYSTEM_ERROR
		return res
	}

	var inputPath, userOutputFile, realUserOutput string
	ioMode := req.IOMode.IOMode
	if ioMode == "File IO" {
		userOutputDir := filepath.Join(req.SubmissionDir, tcID)
		_ = os.Mkdir(userOutputDir, 0o711)
		_ = os.Chown(userOutputDir, req.RunUID, req.RunGID)
		_ = os.Chmod(userOutputDir, 0o711)
		_ = os.Chdir(userOutputDir)
		userOutputFile = filepath.Join(userOutputDir, req.IOMode.Output)
		realUserOutput = filepath.Join(userOutputDir, "stdio.txt")
		if data, e := os.ReadFile(inFile); e == nil {
			_ = os.WriteFile(filepath.Join(userOutputDir, req.IOMode.Input), data, 0o644)
		}
		inputPath = "/dev/null"
	} else {
		userOutputFile = filepath.Join(req.SubmissionDir, tcID+".out")
		realUserOutput = userOutputFile
		inputPath = inFile
	}

	maxReal := req.MaxCpuTime * 3
	maxOutSize := tc.OutputSize * 2
	if maxOutSize < 16*1024*1024 {
		maxOutSize = 16 * 1024 * 1024
	}

	args := []string{
		"--max_cpu_time", strconv.Itoa(req.MaxCpuTime),
		"--max_real_time", strconv.Itoa(maxReal),
		"--max_memory", strconv.FormatInt(req.MaxMemory, 10),
		"--max_stack", strconv.Itoa(128 * 1024 * 1024),
		"--max_output_size", strconv.Itoa(maxOutSize),
		"--exe_path", parts[0],
		"--input_path", inputPath,
		"--output_path", realUserOutput,
		"--error_path", realUserOutput,
		"--log_path", LOG_PATH,
		"--uid", strconv.Itoa(req.RunUID),
		"--gid", strconv.Itoa(req.RunGID),
	}
	for _, a := range parts[1:] {
		args = append(args, "--args", a)
	}
	env := append([]string{"PATH=" + os.Getenv("PATH")}, runCfg.Env...)
	for _, e := range env {
		args = append(args, "--env", e)
	}
	if sr := seccompRuleFor(runCfg.SeccompRule, ioMode); sr != "" {
		args = append(args, "--seccomp_rule_name", sr)
	}
	if runCfg.MemoryLimitCheckOnly == 1 {
		args = append(args, "--memory_limit_check_only", "1")
	}

	jr, err := runJudger(args)
	if err != nil {
		res.Result = RESULT_SYSTEM_ERROR
		res.Error = -11
		return res
	}
	res.CpuTime = jr.CpuTime
	res.RealTime = jr.RealTime
	res.Memory = jr.Memory
	res.Signal = jr.Signal
	res.ExitCode = jr.ExitCode
	res.Error = jr.Error
	res.Result = jr.Result

	if jr.Result == RESULT_SUCCESS {
		if _, e := os.Stat(userOutputFile); e != nil {
			res.Result = RESULT_WRONG_ANSWER
		} else if info.Spj {
			if req.SpjConfig == nil || req.SpjExe == "" {
				res.Result = RESULT_SYSTEM_ERROR
				res.Error = -11
			} else {
				spjRes := runSpj(req, inFile, userOutputFile)
				if spjRes == 1 {
					res.Result = RESULT_WRONG_ANSWER
				} else if spjRes == -1 || spjRes == -11 {
					res.Result = RESULT_SYSTEM_ERROR
					res.Error = -11
				}
			}
		} else {
			md5Hex, ok := compareOutput(userOutputFile, filepath.Join(req.TestCaseDir, tc.OutputName))
			res.OutputMd5 = &md5Hex
			if !ok {
				res.Result = RESULT_WRONG_ANSWER
			}
		}
	}

	if req.Output {
		if data, e := os.ReadFile(userOutputFile); e == nil {
			res.Output = string(data)
		}
	}
	return res
}

func main() {
	scanner := bufio.NewScanner(os.Stdin)
	scanner.Buffer(make([]byte, 1024*1024*64), 1024*1024*64)
	scanner.Scan()
	var req Request
	if err := json.Unmarshal(scanner.Bytes(), &req); err != nil {
		outErr(fmt.Errorf("parse request: %v", err))
		return
	}

	exePath := ""
	if req.Compile != nil {
		p, err := compile(&req)
		if err != nil {
			// 编译错误：返回 CompileError 风格（由 Python 转成 CompileError）
			outCompileError(err.Error())
			return
		}
		exePath = p
	} else {
		exePath = filepath.Join(req.SubmissionDir, req.Run.ExeName)
		if err := os.WriteFile(exePath, []byte(req.Src), 0o500); err != nil {
			outErr(err)
			return
		}
		_ = os.Chown(exePath, req.RunUID, 0)
	}

	infoData, err := os.ReadFile(filepath.Join(req.TestCaseDir, "info"))
	if err != nil {
		outErr(fmt.Errorf("read test case info: %v", err))
		return
	}
	var info TestCaseInfo
	if err := json.Unmarshal(infoData, &info); err != nil {
		outErr(fmt.Errorf("parse test case info: %v", err))
		return
	}

	// 按数字排序测试点 id
	ids := make([]string, 0, len(info.TestCases))
	for id := range info.TestCases {
		ids = append(ids, id)
	}
	sortNumeric(ids)

	poolSize := runtime.NumCPU()
	if n := len(ids); n < poolSize {
		poolSize = n
	}
	if poolSize > 8 {
		poolSize = 8
	}
	if poolSize < 1 {
		poolSize = 1
	}

	results := make([]CaseResult, len(ids))
	sem := make(chan struct{}, poolSize)
	var wg sync.WaitGroup
	for i, id := range ids {
		wg.Add(1)
		go func(idx int, tcID string) {
			defer wg.Done()
			sem <- struct{}{}
			defer func() { <-sem }()
			results[idx] = judgeOne(&req, exePath, info, tcID, info.TestCases[tcID])
		}(i, id)
	}
	wg.Wait()

	outJSON(map[string]interface{}{"err": nil, "data": results})
}

func sortNumeric(ids []string) {
	for i := 0; i < len(ids); i++ {
		for j := i + 1; j < len(ids); j++ {
			a, _ := strconv.Atoi(ids[i])
			b, _ := strconv.Atoi(ids[j])
			if a > b {
				ids[i], ids[j] = ids[j], ids[i]
			}
		}
	}
}

func outJSON(v interface{}) {
	b, _ := json.Marshal(v)
	fmt.Println(string(b))
}

func outErr(err error) {
	outJSON(map[string]interface{}{"err": "JudgeClientError", "data": err.Error()})
}

func outCompileError(msg string) {
	outJSON(map[string]interface{}{"err": "CompileError", "data": msg})
}
