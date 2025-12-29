/**
 * Enhanced Error Boundary with comprehensive error handling
 * Catches React errors, provides recovery suggestions, and detailed logging
 */

import React, { Component, ErrorInfo, ReactNode } from 'react';
import { View, Text, TouchableOpacity, StyleSheet, ScrollView } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { errorMonitoring, ErrorCategory, ErrorSeverity } from '@/services/errorMonitoring';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
  onError?: (error: Error, errorInfo: ErrorInfo) => void;
}

interface State {
  hasError: boolean;
  error: Error | null;
  errorCategory: ErrorCategory;
  retryCount: number;
}

export class ErrorBoundary extends Component<Props, State> {
  private maxRetries = 3;

  constructor(props: Props) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorCategory: ErrorCategory.UI,
      retryCount: 0,
    };
  }

  static getDerivedStateFromError(error: Error): Partial<State> {
    return {
      hasError: true,
      error,
    };
  }

  componentDidCatch(error: Error, errorInfo: ErrorInfo): void {
    // Categorize error
    const category = this.categorizeReactError(error, errorInfo);

    // Log with full context
    errorMonitoring.captureException(error, {
      category,
      severity: ErrorSeverity.ERROR,
      extra: {
        componentStack: errorInfo.componentStack,
        retryCount: this.state.retryCount,
      },
    });

    this.setState({ errorCategory: category });

    // Call custom error handler if provided
    if (this.props.onError) {
      this.props.onError(error, errorInfo);
    }
  }

  private categorizeReactError(error: Error, errorInfo: ErrorInfo): ErrorCategory {
    const message = error.message.toLowerCase();
    const stack = errorInfo.componentStack?.toLowerCase() || '';

    if (message.includes('network') || message.includes('fetch')) {
      return ErrorCategory.NETWORK;
    }
    if (message.includes('auth') || message.includes('unauthorized')) {
      return ErrorCategory.AUTH;
    }
    if (stack.includes('image') || message.includes('image')) {
      return ErrorCategory.OCR;
    }
    
    return ErrorCategory.UI;
  }

  handleReset = (): void => {
    const { retryCount } = this.state;
    
    if (retryCount < this.maxRetries) {
      this.setState({
        hasError: false,
        error: null,
        retryCount: retryCount + 1,
      });
    } else {
      // Too many retries, suggest app restart
      this.setState({
        hasError: true,
        error: new Error('Maximum retry attempts reached'),
      });
    }
  };

  handleReload = (): void => {
    // Force app reload
    if (typeof window !== 'undefined') {
      window.location.reload();
    }
  };

  render(): ReactNode {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      const recovery = errorMonitoring.getRecoverySuggestion(
        this.state.error || new Error('Unknown error'),
        this.state.errorCategory
      );

      const canRetry = this.state.retryCount < this.maxRetries;

      return (
        <ScrollView contentContainerStyle={styles.container}>
          <View style={styles.content}>
            <View style={styles.iconContainer}>
              <Ionicons name="alert-circle" size={64} color="#FF3B30" />
            </View>

            <Text style={styles.title}>
              {recovery?.title || 'Something Went Wrong'}
            </Text>
            
            <Text style={styles.message}>
              {recovery?.message || 
                "We're sorry for the inconvenience. The error has been reported and we'll fix it soon."}
            </Text>

            {__DEV__ && this.state.error && (
              <View style={styles.errorDetails}>
                <Text style={styles.errorLabel}>Error Details (Dev Mode)</Text>
                <ScrollView style={styles.errorScroll} nestedScrollEnabled>
                  <Text style={styles.errorText}>{this.state.error.toString()}</Text>
                  {this.state.error.stack && (
                    <Text style={styles.stackText}>{this.state.error.stack}</Text>
                  )}
                </ScrollView>
              </View>
            )}

            {this.state.retryCount > 0 && (
              <Text style={styles.retryInfo}>
                Retry attempt {this.state.retryCount} of {this.maxRetries}
              </Text>
            )}

            <View style={styles.actions}>
              {canRetry ? (
                <TouchableOpacity style={styles.primaryButton} onPress={this.handleReset}>
                  <Ionicons name="refresh" size={20} color="#FFF" style={styles.buttonIcon} />
                  <Text style={styles.primaryButtonText}>
                    {recovery?.action?.label || 'Try Again'}
                  </Text>
                </TouchableOpacity>
              ) : (
                <TouchableOpacity style={styles.primaryButton} onPress={this.handleReload}>
                  <Ionicons name="reload" size={20} color="#FFF" style={styles.buttonIcon} />
                  <Text style={styles.primaryButtonText}>Restart App</Text>
                </TouchableOpacity>
              )}

              <TouchableOpacity 
                style={styles.secondaryButton} 
                onPress={() => errorMonitoring.clearBreadcrumbs()}
              >
                <Text style={styles.secondaryButtonText}>Report Issue</Text>
              </TouchableOpacity>
            </View>

            <Text style={styles.helpText}>
              If the problem persists, please contact support
            </Text>
          </View>
        </ScrollView>
      );
    }

    return this.props.children;
  }
}

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#F5F5F5',
    padding: 20,
  },
  content: {
    alignItems: 'center',
    maxWidth: 500,
    width: '100%',
  },
  iconContainer: {
    marginBottom: 20,
  },
  title: {
    fontSize: 26,
    fontWeight: '700',
    color: '#1C1C1E',
    marginBottom: 12,
    textAlign: 'center',
  },
  message: {
    fontSize: 16,
    color: '#666',
    textAlign: 'center',
    marginBottom: 24,
    lineHeight: 24,
    paddingHorizontal: 16,
  },
  errorDetails: {
    backgroundColor: '#FFE5E5',
    padding: 16,
    borderRadius: 12,
    marginBottom: 20,
    width: '100%',
    maxHeight: 200,
  },
  errorLabel: {
    fontSize: 12,
    fontWeight: '600',
    color: '#C00',
    marginBottom: 8,
  },
  errorScroll: {
    maxHeight: 150,
  },
  errorText: {
    fontSize: 12,
    color: '#C00',
    fontFamily: 'monospace',
    marginBottom: 8,
  },
  stackText: {
    fontSize: 10,
    color: '#999',
    fontFamily: 'monospace',
  },
  retryInfo: {
    fontSize: 14,
    color: '#999',
    marginBottom: 16,
  },
  actions: {
    width: '100%',
    gap: 12,
    marginBottom: 16,
  },
  primaryButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#007AFF',
    paddingVertical: 14,
    paddingHorizontal: 32,
    borderRadius: 12,
    width: '100%',
  },
  buttonIcon: {
    marginRight: 8,
  },
  primaryButtonText: {
    color: '#FFF',
    fontSize: 16,
    fontWeight: '600',
  },
  secondaryButton: {
    paddingVertical: 12,
    paddingHorizontal: 32,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#007AFF',
    width: '100%',
    alignItems: 'center',
  },
  secondaryButtonText: {
    color: '#007AFF',
    fontSize: 16,
    fontWeight: '600',
  },
  helpText: {
    fontSize: 12,
    color: '#999',
    textAlign: 'center',
  },
});

