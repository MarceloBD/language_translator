/**
 * Translation history screen
 * PERFORMANCE OPTIMIZED: Memoization, getItemLayout, optimized renders
 */

import React, { useEffect, useState, useCallback, useMemo } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  ActivityIndicator,
  RefreshControl,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS } from '@/constants/theme';
import { getUsageHistory, UsageRecord } from '@/services/subscription';
import { memoize } from '@/utils/performance';

export default function HistoryScreen(): React.JSX.Element {
  const [records, setRecords] = useState<UsageRecord[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [totalCount, setTotalCount] = useState(0);

  const loadHistory = async (refresh = false) => {
    if (refresh) {
      setIsRefreshing(true);
    } else {
      setIsLoading(true);
    }

    try {
      const data = await getUsageHistory(50, 0);
      setRecords(data.records);
      setTotalCount(data.total_count);
    } catch (error) {
      console.error('Failed to load history:', error);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  // PERFORMANCE: Memoize date formatting
  const formatDate = useMemo(
    () => memoize((dateString: string): string => {
      const date = new Date(dateString);
      return date.toLocaleDateString(undefined, {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    }),
    []
  );

  // PERFORMANCE: Memoized render function
  const renderItem = useCallback(({ item }: { item: UsageRecord }) => (
    <View style={styles.recordItem}>
      <View style={styles.recordHeader}>
        <View style={styles.languageTag}>
          <Text style={styles.languageText}>
            {item.source_language?.toUpperCase() || '??'} → {item.target_language?.toUpperCase() || '??'}
          </Text>
        </View>
        <Text style={styles.dateText}>{formatDate(item.created_at)}</Text>
      </View>
      
      {item.original_text_preview && (
        <Text style={styles.previewText} numberOfLines={2}>
          {item.original_text_preview}
        </Text>
      )}
      
      <View style={styles.recordStats}>
        <View style={styles.statItem}>
          <Ionicons name="layers" size={14} color={COLORS.text.muted} />
          <Text style={styles.statText}>{item.pages_used} page{item.pages_used > 1 ? 's' : ''}</Text>
        </View>
        {item.ocr_quality && (
          <View style={styles.statItem}>
            <Ionicons name="analytics" size={14} color={COLORS.text.muted} />
            <Text style={styles.statText}>{Math.round(item.ocr_quality * 100)}% OCR</Text>
          </View>
        )}
      </View>
    </View>
  ), [formatDate]);

  // PERFORMANCE: Memoized empty component
  const renderEmpty = useCallback(() => (
    <View style={styles.emptyContainer}>
      <Ionicons name="time-outline" size={64} color={COLORS.text.muted} />
      <Text style={styles.emptyTitle}>No History Yet</Text>
      <Text style={styles.emptyText}>
        Your translation history will appear here after you process your first image.
      </Text>
    </View>
  ), []);

  // PERFORMANCE: Memoized key extractor
  const keyExtractor = useCallback((item: UsageRecord) => item.record_id, []);

  // PERFORMANCE: Optimized getItemLayout for better scroll performance
  const getItemLayout = useCallback(
    (data: any, index: number) => ({
      length: 120, // Estimated item height
      offset: 120 * index,
      index,
    }),
    []
  );

  if (isLoading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={COLORS.accent.main} />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <FlatList
        data={records}
        renderItem={renderItem}
        keyExtractor={keyExtractor}
        getItemLayout={getItemLayout}
        contentContainerStyle={styles.listContent}
        ListEmptyComponent={renderEmpty}
        // PERFORMANCE: Optimized FlatList props
        removeClippedSubviews={true}
        maxToRenderPerBatch={10}
        updateCellsBatchingPeriod={50}
        initialNumToRender={10}
        windowSize={5}
        refreshControl={
          <RefreshControl
            refreshing={isRefreshing}
            onRefresh={() => loadHistory(true)}
            tintColor={COLORS.accent.main}
          />
        }
        ListHeaderComponent={
          totalCount > 0 ? (
            <Text style={styles.headerText}>
              {totalCount} translation{totalCount > 1 ? 's' : ''}
            </Text>
          ) : null
        }
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background.primary,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  listContent: {
    padding: SPACING.md,
    flexGrow: 1,
  },
  headerText: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    marginBottom: SPACING.md,
  },
  recordItem: {
    backgroundColor: COLORS.background.secondary,
    borderRadius: BORDER_RADIUS.lg,
    padding: SPACING.md,
    marginBottom: SPACING.sm,
  },
  recordHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: SPACING.sm,
  },
  languageTag: {
    backgroundColor: COLORS.accent.main + '20',
    paddingVertical: SPACING.xs,
    paddingHorizontal: SPACING.sm,
    borderRadius: BORDER_RADIUS.sm,
  },
  languageText: {
    color: COLORS.accent.main,
    fontSize: FONT_SIZES.xs,
    fontWeight: '600',
  },
  dateText: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
  },
  previewText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.sm,
    lineHeight: 20,
    marginBottom: SPACING.sm,
  },
  recordStats: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.xs,
  },
  statText: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: SPACING.xl,
  },
  emptyTitle: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xl,
    fontWeight: '600',
    marginTop: SPACING.md,
    marginBottom: SPACING.sm,
  },
  emptyText: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.md,
    textAlign: 'center',
    lineHeight: 24,
  },
});

