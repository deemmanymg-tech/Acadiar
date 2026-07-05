import time
import unittest

from acadiar.os_core import ExecutionPipeline, PipelineRequest, MemoryGraph, get_token_engine, ModelDescriptor, ModelRegistry


class TestAcadiarOsOptimizationContract(unittest.TestCase):
    def test_memory_views_share_one_graph(self):
        graph = MemoryGraph()
        graph.episodic_memory.add('event one')
        graph.vector_memory.add('semantic one')
        graph.longterm_memory.add('fact one')
        graph.conversation_memory.add('working one')
        self.assertEqual(len(graph.records()), 4)
        self.assertEqual(len(graph.records(layer='episodic')), 1)
        self.assertIs(graph.vector_memory.graph, graph)
        self.assertIs(graph.conversation_memory.graph, graph)

    def test_token_engine_singleton_and_batch_cache(self):
        a = get_token_engine()
        b = get_token_engine()
        self.assertIs(a, b)
        batch = a.batch_encode(['alpha', 'beta'])
        self.assertEqual(batch.lengths, [5, 4])
        self.assertEqual(a.decode(a.encode('alpha')), 'alpha')

    def test_indexed_model_registry_routes_by_capability_and_hardware(self):
        reg = ModelRegistry()
        reg.register(ModelDescriptor('m1', ('chat',), ('cpu',), loaded=True, metadata={'kv_cache': True}))
        reg.register(ModelDescriptor('m2', ('vision',), ('gpu',), loaded=False))
        self.assertEqual(reg.route(capability='chat', hardware='cpu', require_loaded=True).name, 'm1')
        self.assertIsNone(reg.route(capability='vision', hardware='gpu', require_loaded=True))
        self.assertIn('chat', reg.indexes()['capability_index'])

    def test_pipeline_enforces_contract_and_async_memory(self):
        pipe = ExecutionPipeline()
        pipe.seed_memory(['ACADIAR has a unified memory graph.', 'Token budgets are enforced before generation.'])
        receipt = pipe.run(PipelineRequest(text='What is optimized?', token_budget=128))
        try:
            self.assertTrue(receipt.performance_constraints['single_memory_graph'])
            self.assertTrue(receipt.performance_constraints['single_token_engine'])
            self.assertTrue(receipt.performance_constraints['no_sync_memory_writes'])
            self.assertTrue(receipt.performance_constraints['indexed_model_registry'])
            self.assertTrue(receipt.performance_constraints['weighted_context_builder'])
            self.assertTrue(receipt.performance_constraints['token_budget_before_generation'])
            self.assertTrue(receipt.performance_constraints['kv_cache_required'])
            self.assertTrue(receipt.async_memory_write)
            self.assertLessEqual(receipt.context['tokens_used'], receipt.context['token_budget'])
            time.sleep(0.08)
            self.assertGreaterEqual(len(pipe.memory.records()), 3)
        finally:
            pipe.shutdown()


if __name__ == '__main__':
    unittest.main()
