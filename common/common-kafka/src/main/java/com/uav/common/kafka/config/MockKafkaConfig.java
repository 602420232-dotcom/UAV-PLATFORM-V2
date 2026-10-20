package com.uav.common.kafka.config;

import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.clients.producer.RecordMetadata;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.core.ProducerFactory;
import org.springframework.kafka.support.SendResult;
import org.springframework.messaging.Message;

import java.lang.reflect.Constructor;
import java.util.concurrent.CompletableFuture;

/**
 * Mock Kafka Config
 * 当 {@code uav.kafka.mock=true} 时提供一个 mock KafkaTemplate bean，
 * 避免 AlgorithmTaskProducer 因缺少 KafkaTemplate 而无法启动。
 */
@Configuration
@ConditionalOnProperty(name = "uav.kafka.mock", havingValue = "true")
public class MockKafkaConfig {

    @Bean
    public KafkaTemplate<String, String> kafkaTemplate() {
        return new MockKafkaTemplate();
    }

    /**
     * Mock KafkaTemplate 实现 —— 所有发送操作静默成功，不连接真实 Kafka。
     */
    @SuppressWarnings("unchecked")
    private static class MockKafkaTemplate extends KafkaTemplate<String, String> {

        public MockKafkaTemplate() {
            super((ProducerFactory<String, String>) new MockProducerFactory());
        }

        @Override
        public CompletableFuture<SendResult<String, String>> send(String topic, String key, String data) {
            return CompletableFuture.completedFuture(
                    mockSendResult(new ProducerRecord<>(topic, key, data))
            );
        }

        @Override
        public CompletableFuture<SendResult<String, String>> send(String topic, String data) {
            return CompletableFuture.completedFuture(
                    mockSendResult(new ProducerRecord<>(topic, data))
            );
        }

        @Override
        public CompletableFuture<SendResult<String, String>> send(ProducerRecord<String, String> record) {
            return CompletableFuture.completedFuture(mockSendResult(record));
        }

        @Override
        public CompletableFuture<SendResult<String, String>> send(Message<?> message) {
            return CompletableFuture.completedFuture(
                    mockSendResult(new ProducerRecord<>("mock-topic", (String) message.getPayload()))
            );
        }

        private SendResult<String, String> mockSendResult(ProducerRecord<String, String> record) {
            try {
                org.apache.kafka.common.TopicPartition tp =
                        new org.apache.kafka.common.TopicPartition(record.topic(), 0);
                RecordMetadata metadata = createRecordMetadata(tp);
                return new SendResult<>(record, metadata);
            } catch (Exception e) {
                throw new RuntimeException("Failed to create mock SendResult", e);
            }
        }

        private RecordMetadata createRecordMetadata(org.apache.kafka.common.TopicPartition tp) throws Exception {
            Constructor<?>[] constructors = RecordMetadata.class.getConstructors();
            for (Constructor<?> ctor : constructors) {
                Class<?>[] paramTypes = ctor.getParameterTypes();
                // Try 7-arg constructor (TopicPartition, long, long, long, Long, int, int)
                if (paramTypes.length == 7) {
                    return (RecordMetadata) ctor.newInstance(tp, 0L, 0L, System.currentTimeMillis(), 0L, 0, 0);
                }
                // Try 8-arg constructor (TopicPartition, long, long, long, long, int, int, int)
                if (paramTypes.length == 8) {
                    return (RecordMetadata) ctor.newInstance(tp, 0L, 0L, System.currentTimeMillis(), 0L, 0, 0, 0);
                }
            }
            throw new IllegalStateException("No compatible RecordMetadata constructor found");
        }
    }

    private static class MockProducerFactory implements ProducerFactory<String, String> {
        @Override
        public org.apache.kafka.clients.producer.Producer<String, String> createProducer() {
            return null;
        }
        @Override
        public boolean transactionCapable() { return false; }
    }
}
