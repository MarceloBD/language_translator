/**
 * Results screen - Display OCR and translation results
 */

import React, { useCallback, useEffect } from 'react';
import { View, StyleSheet, SafeAreaView } from 'react-native';
import { useRouter } from 'expo-router';
import { COLORS } from '@/constants/theme';
import { useTranslationStore } from '@/store';
import { ResultsView, ErrorView } from '@/components';

export default function ResultsScreen(): React.JSX.Element {
  const router = useRouter();
  
  const {
    currentResult,
    processingError,
    getWordTranslation,
    clearResult,
  } = useTranslationStore();

  // Navigate back if no result
  useEffect(() => {
    if (!currentResult && !processingError) {
      router.replace('/');
    }
  }, [currentResult, processingError, router]);

  const handleNewScan = useCallback(() => {
    clearResult();
    router.replace('/');
  }, [clearResult, router]);

  // Show error if there's one
  if (processingError) {
    return (
      <SafeAreaView style={styles.container}>
        <ErrorView
          message={processingError}
          onRetry={handleNewScan}
        />
      </SafeAreaView>
    );
  }

  // Show nothing while navigating back
  if (!currentResult) {
    return <View style={styles.container} />;
  }

  return (
    <SafeAreaView style={styles.container}>
      <ResultsView
        result={currentResult}
        getWordTranslation={getWordTranslation}
        onNewScan={handleNewScan}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background.primary,
  },
});

