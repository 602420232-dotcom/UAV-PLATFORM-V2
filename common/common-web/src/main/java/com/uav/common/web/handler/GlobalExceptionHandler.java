package com.uav.common.web.handler;

import com.uav.common.core.exception.BizException;
import com.uav.common.core.result.Result;
import com.uav.common.core.result.ResultCode;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.ConstraintViolationException;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.BindException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.web.servlet.NoHandlerFoundException;
import org.springframework.web.servlet.resource.NoResourceFoundException;
import org.springframework.security.authorization.AuthorizationDeniedException;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.util.stream.Collectors;

/**
 * 全局异常处理器
 */
@Slf4j
@RestControllerAdvice
public class GlobalExceptionHandler {

    /**
     * 权限不足（Spring Security 方法级校验）→ HTTP 403
     * P6-5 阶段 2：不再包装成 HTTP 200 + code=2000。
     */
    @ExceptionHandler({AccessDeniedException.class, AuthorizationDeniedException.class})
    public ResponseEntity<Result<Void>> handleAccessDenied(Exception e, HttpServletRequest request) {
        log.warn("权限不足 [{}] - {}", request.getRequestURI(), e.getMessage());
        return ResponseEntity.status(HttpStatus.FORBIDDEN)
                .body(Result.error(403, "无权限访问该资源"));
    }

    /**
     * 不存在的路由/已禁用的端点（如 springdoc 关闭后的 /v3/api-docs）→ 404
     */
    @ExceptionHandler({NoResourceFoundException.class, NoHandlerFoundException.class})
    public ResponseEntity<Result<Void>> handleNotFound(Exception e, HttpServletRequest request) {
        log.warn("资源不存在 [{}] - {}", request.getRequestURI(), e.getMessage());
        return ResponseEntity.status(HttpStatus.NOT_FOUND)
                .body(Result.error(404, "资源不存在"));
    }

    /**
     * 业务异常
     *
     * @param e 业务异常
     * @param request HTTP请求
     * @return 错误结果
     */
    @ExceptionHandler(BizException.class)
    public Result<Void> handleBizException(BizException e, HttpServletRequest request) {
        log.warn("业务异常 [{}] - {}", request.getRequestURI(), e.getMessage());
        return Result.error(e.getCode(), e.getMessage());
    }

    /**
     * 方法参数校验异常（@Valid @RequestBody）
     *
     * @param e 方法参数校验异常
     * @param request HTTP请求
     * @return 错误结果
     */
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public Result<Void> handleMethodArgumentNotValid(MethodArgumentNotValidException e, HttpServletRequest request) {
        String message = e.getBindingResult().getFieldErrors().stream()
                .map(FieldError::getDefaultMessage)
                .collect(Collectors.joining(", "));
        log.warn("参数校验失败 [{}] - {}", request.getRequestURI(), message);
        return Result.error(ResultCode.BAD_REQUEST.getCode(), message);
    }

    /**
     * 绑定异常（@ModelAttribute）
     *
     * @param e 绑定异常
     * @param request HTTP请求
     * @return 错误结果
     */
    @ExceptionHandler(BindException.class)
    public Result<Void> handleBindException(BindException e, HttpServletRequest request) {
        String message = e.getFieldErrors().stream()
                .map(FieldError::getDefaultMessage)
                .collect(Collectors.joining(", "));
        log.warn("参数绑定失败 [{}] - {}", request.getRequestURI(), message);
        return Result.error(ResultCode.BAD_REQUEST.getCode(), message);
    }

    /**
     * 约束校验异常（@Validated 方法参数）
     *
     * @param e 约束校验异常
     * @param request HTTP请求
     * @return 错误结果
     */
    @ExceptionHandler(ConstraintViolationException.class)
    public Result<Void> handleConstraintViolation(ConstraintViolationException e, HttpServletRequest request) {
        String message = e.getConstraintViolations().stream()
                .map(ConstraintViolation::getMessage)
                .collect(Collectors.joining(", "));
        log.warn("约束校验失败 [{}] - {}", request.getRequestURI(), message);
        return Result.error(ResultCode.BAD_REQUEST.getCode(), message);
    }

    /**
     * 非法参数异常
     *
     * @param e 非法参数异常
     * @param request HTTP请求
     * @return 错误结果
     */
    @ExceptionHandler(IllegalArgumentException.class)
    public Result<Void> handleIllegalArgument(IllegalArgumentException e, HttpServletRequest request) {
        log.warn("非法参数 [{}] - {}", request.getRequestURI(), e.getMessage());
        return Result.error(ResultCode.BAD_REQUEST.getCode(), e.getMessage());
    }

    /**
     * 其他所有异常
     *
     * @param e 异常
     * @param request HTTP请求
     * @return 错误结果
     */
    @ExceptionHandler(Exception.class)
    public Result<Void> handleException(Exception e, HttpServletRequest request) {
        log.error("系统异常 [{}]", request.getRequestURI(), e);
        return Result.error(ResultCode.INTERNAL_ERROR);
    }
}
