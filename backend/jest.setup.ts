// Global test setup for backend tests

// Set test environment variables
process.env.NODE_ENV = 'test'
process.env.PORT = '3001'
process.env.AI_SERVICE_URL = 'http://localhost:8000'

// Increase timeout for integration tests
jest.setTimeout(10000)

// Mock console methods in tests to reduce noise
global.console = {
  ...console,
  // Uncomment to suppress console output in tests
  // log: jest.fn(),
  // debug: jest.fn(),
  // info: jest.fn(),
  // warn: jest.fn(),
  error: console.error, // Keep errors visible
}
