"""Software Service handler for external agents."""
import json
from typing import Any, Dict

from src.agents.external_agent.base.base_handler import BaseHandler


class SoftwareServiceHandler(BaseHandler):
    """Handler for software service integration.
    
    Supports:
    - Database connections
    - Message queues
    - Cache services
    - Other software services
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize Software Service handler.
        
        Args:
            config: Configuration dictionary with:
                - service_type: Type of service (database, queue, cache, etc.)
                - connection_string: Connection string or config
                - query_template: Optional query template
        """
        super().__init__(config)
        self.service_type = config.get('service_type', 'database')
        self.connection_string = config.get('connection_string', '')
        self.query_template = config.get('query_template')
        self.connection: Any = None
        
        if not self.connection_string:
            raise ValueError("connection_string is required for SoftwareServiceHandler")
    
    async def initialize(self) -> None:
        """Initialize connection to software service."""
        print(f"[DEBUG] Initializing SoftwareServiceHandler")
        print(f"[DEBUG] Service type: {self.service_type}")
        
        try:
            if self.service_type == 'database':
                # Initialize database connection
                # Support common databases
                if 'postgresql://' in self.connection_string or 'postgres://' in self.connection_string:
                    import asyncpg
                    # Parse connection string
                    self.connection = await asyncpg.connect(self.connection_string)
                    print("[DEBUG] PostgreSQL connection established")
                
                elif 'mysql://' in self.connection_string or 'mariadb://' in self.connection_string:
                    import aiomysql
                    # Parse and connect (simplified)
                    print("[DEBUG] MySQL connection (not fully implemented)")
                    # self.connection = await aiomysql.connect(...)
                
                elif 'sqlite://' in self.connection_string or self.connection_string.endswith('.db'):
                    import aiosqlite
                    db_path = self.connection_string.replace('sqlite://', '')
                    self.connection = await aiosqlite.connect(db_path)
                    print("[DEBUG] SQLite connection established")
                
                else:
                    raise ValueError(f"Unsupported database type in connection string")
            
            elif self.service_type == 'queue':
                # Initialize message queue connection
                if 'redis://' in self.connection_string:
                    import redis.asyncio as redis
                    self.connection = redis.from_url(self.connection_string)
                    print("[DEBUG] Redis queue connection established")
                else:
                    raise ValueError(f"Unsupported queue type: {self.service_type}")
            
            elif self.service_type == 'cache':
                # Initialize cache connection
                if 'redis://' in self.connection_string:
                    import redis.asyncio as redis
                    self.connection = redis.from_url(self.connection_string)
                    print("[DEBUG] Redis cache connection established")
                else:
                    raise ValueError(f"Unsupported cache type: {self.service_type}")
            
            else:
                raise ValueError(f"Unsupported service type: {self.service_type}")
            
            self._set_initialized(True)
            print("[DEBUG] SoftwareServiceHandler initialized")
            
        except Exception as e:
            print(f"[DEBUG] ERROR: Failed to initialize service connection: {e}")
            raise
    
    async def process(self, query: str) -> Dict[str, Any]:
        """Process query by executing service operation.
        
        Args:
            query: Input query (SQL, command, etc.)
            
        Returns:
            Service response as dictionary
        """
        if not self.connection:
            raise RuntimeError("Service not connected. Call initialize() first.")
        
        print(f"[DEBUG] Processing service query: {query[:100]}...")
        
        try:
            if self.service_type == 'database':
                # Execute SQL query
                try:
                    parsed_query = json.loads(query)
                    sql = parsed_query.get('sql', query)
                except json.JSONDecodeError:
                    sql = query
                
                # Execute query
                if hasattr(self.connection, 'fetch'):
                    # asyncpg
                    rows = await self.connection.fetch(sql)
                    result = {
                        'result': [dict(row) for row in rows],
                        'count': len(rows)
                    }
                elif hasattr(self.connection, 'execute'):
                    # aiosqlite
                    cursor = await self.connection.execute(sql)
                    rows = await cursor.fetchall()
                    columns = [desc[0] for desc in cursor.description] if cursor.description else []
                    result = {
                        'result': [dict(zip(columns, row)) for row in rows],
                        'count': len(rows)
                    }
                else:
                    raise ValueError("Unsupported database connection type")
            
            elif self.service_type == 'queue':
                # Queue operations
                try:
                    parsed = json.loads(query)
                    operation = parsed.get('operation', 'push')
                    data = parsed.get('data', query)
                    
                    if operation == 'push':
                        await self.connection.lpush('queue', json.dumps(data))
                        result = {'status': 'pushed', 'data': data}
                    elif operation == 'pop':
                        item = await self.connection.rpop('queue')
                        result = {'status': 'popped', 'data': json.loads(item) if item else None}
                    else:
                        raise ValueError(f"Unsupported queue operation: {operation}")
                except json.JSONDecodeError:
                    # Simple push
                    await self.connection.lpush('queue', query)
                    result = {'status': 'pushed', 'data': query}
            
            elif self.service_type == 'cache':
                # Cache operations
                try:
                    parsed = json.loads(query)
                    operation = parsed.get('operation', 'get')
                    key = parsed.get('key', 'default')
                    value = parsed.get('value')
                    
                    if operation == 'get':
                        cached = await self.connection.get(key)
                        result = {'key': key, 'value': json.loads(cached) if cached else None}
                    elif operation == 'set':
                        await self.connection.set(key, json.dumps(value))
                        result = {'key': key, 'status': 'set', 'value': value}
                    else:
                        raise ValueError(f"Unsupported cache operation: {operation}")
                except json.JSONDecodeError:
                    # Simple get
                    cached = await self.connection.get(query)
                    result = {'key': query, 'value': json.loads(cached) if cached else None}
            
            else:
                raise ValueError(f"Unsupported service type: {self.service_type}")
            
            print(f"[DEBUG] Service response: {result}")
            return result
            
        except Exception as e:
            print(f"[DEBUG] Service error: {e}")
            raise Exception(f"Service operation failed: {str(e)}")
    
    async def cleanup(self) -> None:
        """Close service connection."""
        if self.connection:
            if hasattr(self.connection, 'close'):
                await self.connection.close()
            elif hasattr(self.connection, 'aclose'):
                await self.connection.aclose()
            self.connection = None
            self._set_initialized(False)
            print("[DEBUG] SoftwareServiceHandler cleaned up")


