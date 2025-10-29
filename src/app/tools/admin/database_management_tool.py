#!/usr/bin/env python3
"""
Database Management Tool for Admin Operations
"""

import json
from typing import Dict, Any
from sqlalchemy import text, func
from sqlalchemy.ext.asyncio import AsyncSession

from ..base_tool import BaseTool
from app.core.database import AsyncSessionLocal
from app.core.logging import get_logger

logger = get_logger("app.tools.admin.database_management")


class DatabaseManagementTool(BaseTool):
    """Admin tool for database management and monitoring"""
    
    @property
    def name(self) -> str:
        return "admin_database_management"
    
    @property
    def description(self) -> str:
        return "Monitor database health, table sizes, and perform basic database operations for administrative purposes"
    
    @property
    def parameters(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "get_database_overview",
                        "get_table_sizes",
                        "get_table_row_counts",
                        "get_database_health",
                        "get_connection_stats",
                        "get_index_usage"
                    ],
                    "description": "The type of database management operation to perform"
                },
                "table_name": {
                    "type": "string",
                    "description": "Specific table name for detailed analysis"
                }
            },
            "required": ["action"]
        }
    
    def execute(self, arguments: Dict[str, Any]) -> str:
        """Execute the database management operation"""
        logger.info(f"Executing database management operation: {arguments.get('action')}")
        
        try:
            import asyncio
            import concurrent.futures
            
            with concurrent.futures.ThreadPoolExecutor() as executor:
                def run_async():
                    new_loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(new_loop)
                    try:
                        return new_loop.run_until_complete(self._execute_async(arguments))
                    finally:
                        new_loop.close()
                
                future = executor.submit(run_async)
                return future.result()
        except Exception as e:
            logger.error(f"Error executing database management: {e}", exc_info=True)
            return f"Error executing database management: {str(e)}"
    
    async def _execute_async(self, arguments: Dict[str, Any]) -> str:
        """Execute the async database management operation"""
        action = arguments.get("action")
        
        try:
            async with AsyncSessionLocal() as session:
                if action == "get_database_overview":
                    return await self._get_database_overview(session, arguments)
                elif action == "get_table_sizes":
                    return await self._get_table_sizes(session, arguments)
                elif action == "get_table_row_counts":
                    return await self._get_table_row_counts(session, arguments)
                elif action == "get_database_health":
                    return await self._get_database_health(session, arguments)
                elif action == "get_connection_stats":
                    return await self._get_connection_stats(session, arguments)
                elif action == "get_index_usage":
                    return await self._get_index_usage(session, arguments)
                else:
                    return f"Unknown action: {action}"
        except Exception as e:
            logger.error(f"Database error in database management: {e}", exc_info=True)
            return f"Database error: {str(e)}"
    
    async def _get_database_overview(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get overall database overview and statistics"""
        # Get database size
        size_result = await session.execute(
            text("""
                SELECT 
                    pg_size_pretty(pg_database_size(current_database())) as database_size,
                    pg_database_size(current_database()) as database_size_bytes
            """)
        )
        size_stats = size_result.fetchone()
        
        # Get table count
        table_result = await session.execute(
            text("""
                SELECT COUNT(*) as table_count
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """)
        )
        table_count = table_result.fetchone()
        
        # Get total row count across all tables
        row_result = await session.execute(
            text("""
                SELECT SUM(reltuples) as estimated_total_rows
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = 'public' AND c.relkind = 'r'
            """)
        )
        row_count = row_result.fetchone()
        
        return json.dumps({
            "database_name": "ai_chat_api",
            "database_size": size_stats[0] if size_stats else "Unknown",
            "database_size_bytes": size_stats[1] if size_stats else 0,
            "table_count": table_count[0] if table_count else 0,
            "estimated_total_rows": int(row_count[0]) if row_count and row_count[0] else 0
        }, indent=2)
    
    async def _get_table_sizes(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get table sizes and storage information"""
        result = await session.execute(
            text("""
                SELECT 
                    schemaname,
                    tablename,
                    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as total_size,
                    pg_size_pretty(pg_relation_size(schemaname||'.'||tablename)) as table_size,
                    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename) - pg_relation_size(schemaname||'.'||tablename)) as index_size,
                    pg_total_relation_size(schemaname||'.'||tablename) as total_size_bytes
                FROM pg_tables 
                WHERE schemaname = 'public'
                ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
            """)
        )
        
        tables = result.fetchall()
        return json.dumps([{
            "schema": table[0],
            "table_name": table[1],
            "total_size": table[2],
            "table_size": table[3],
            "index_size": table[4],
            "total_size_bytes": table[5]
        } for table in tables], indent=2)
    
    async def _get_table_row_counts(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get row counts for all tables"""
        table_name = arguments.get("table_name")
        
        if table_name:
            # Get specific table row count
            result = await session.execute(
                text("SELECT COUNT(*) as row_count FROM :table_name"),
                {"table_name": table_name}
            )
            row_count = result.fetchone()
            return json.dumps({
                "table_name": table_name,
                "row_count": row_count[0] if row_count else 0
            }, indent=2)
        else:
            # Get all table row counts
            result = await session.execute(
                text("""
                    SELECT 
                        schemaname,
                        tablename,
                        n_tup_ins as inserts,
                        n_tup_upd as updates,
                        n_tup_del as deletes,
                        n_live_tup as live_rows,
                        n_dead_tup as dead_rows
                    FROM pg_stat_user_tables 
                    WHERE schemaname = 'public'
                    ORDER BY n_live_tup DESC
                """)
            )
            
            tables = result.fetchall()
            return json.dumps([{
                "schema": table[0],
                "table_name": table[1],
                "inserts": table[2] or 0,
                "updates": table[3] or 0,
                "deletes": table[4] or 0,
                "live_rows": table[5] or 0,
                "dead_rows": table[6] or 0
            } for table in tables], indent=2)
    
    async def _get_database_health(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get database health metrics"""
        # Get connection count
        conn_result = await session.execute(
            text("""
                SELECT 
                    count(*) as active_connections,
                    count(*) FILTER (WHERE state = 'active') as active_queries,
                    count(*) FILTER (WHERE state = 'idle') as idle_connections
                FROM pg_stat_activity 
                WHERE datname = current_database()
            """)
        )
        conn_stats = conn_result.fetchone()
        
        # Get cache hit ratio
        cache_result = await session.execute(
            text("""
                SELECT 
                    sum(heap_blks_read) as heap_read,
                    sum(heap_blks_hit) as heap_hit,
                    CASE 
                        WHEN sum(heap_blks_hit) + sum(heap_blks_read) = 0 THEN 0
                        ELSE sum(heap_blks_hit) * 100.0 / (sum(heap_blks_hit) + sum(heap_blks_read))
                    END as cache_hit_ratio
                FROM pg_statio_user_tables
            """)
        )
        cache_stats = cache_result.fetchone()
        
        # Get transaction statistics
        txn_result = await session.execute(
            text("""
                SELECT 
                    xact_commit as commits,
                    xact_rollback as rollbacks,
                    CASE 
                        WHEN xact_commit + xact_rollback = 0 THEN 0
                        ELSE xact_rollback * 100.0 / (xact_commit + xact_rollback)
                    END as rollback_ratio
                FROM pg_stat_database 
                WHERE datname = current_database()
            """)
        )
        txn_stats = txn_result.fetchone()
        
        return json.dumps({
            "connection_health": {
                "active_connections": conn_stats[0] or 0,
                "active_queries": conn_stats[1] or 0,
                "idle_connections": conn_stats[2] or 0
            },
            "cache_performance": {
                "heap_reads": cache_stats[0] or 0,
                "heap_hits": cache_stats[1] or 0,
                "cache_hit_ratio_percent": float(cache_stats[2]) if cache_stats[2] else 0
            },
            "transaction_health": {
                "commits": txn_stats[0] or 0,
                "rollbacks": txn_stats[1] or 0,
                "rollback_ratio_percent": float(txn_stats[2]) if txn_stats[2] else 0
            }
        }, indent=2)
    
    async def _get_connection_stats(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get database connection statistics"""
        result = await session.execute(
            text("""
                SELECT 
                    state,
                    count(*) as connection_count,
                    max(now() - query_start) as longest_query_duration
                FROM pg_stat_activity 
                WHERE datname = current_database()
                GROUP BY state
                ORDER BY connection_count DESC
            """)
        )
        
        connections = result.fetchall()
        return json.dumps([{
            "state": conn[0] or "unknown",
            "connection_count": conn[1],
            "longest_query_duration": str(conn[2]) if conn[2] else None
        } for conn in connections], indent=2)
    
    async def _get_index_usage(self, session: AsyncSession, arguments: Dict[str, Any]) -> str:
        """Get index usage statistics"""
        result = await session.execute(
            text("""
                SELECT 
                    schemaname,
                    tablename,
                    indexname,
                    idx_scan as index_scans,
                    idx_tup_read as tuples_read,
                    idx_tup_fetch as tuples_fetched,
                    pg_size_pretty(pg_relation_size(indexrelid)) as index_size
                FROM pg_stat_user_indexes 
                WHERE schemaname = 'public'
                ORDER BY idx_scan DESC
                LIMIT 20
            """)
        )
        
        indexes = result.fetchall()
        return json.dumps([{
            "schema": index[0],
            "table_name": index[1],
            "index_name": index[2],
            "index_scans": index[3] or 0,
            "tuples_read": index[4] or 0,
            "tuples_fetched": index[5] or 0,
            "index_size": index[6]
        } for index in indexes], indent=2)
