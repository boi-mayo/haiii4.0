// sort_bench.c
// Simple sorting benchmark harness for cache analysis.
//
// Usage: ./sort_bench <alg> <N>
//   alg ∈ {mergesort, quicksort, heapsort}
//   N = number of elements (e.g., 1000000)
//
// This is intentionally minimal. Students are expected to:
//   - Reason about memory access patterns of each algorithm.
//   - Use drcachesim-based tools to analyze cache behavior.

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

// ---------------------------------------------------------
// Utility
// ---------------------------------------------------------

static void die(const char *msg) {
    fprintf(stderr, "ERROR: %s\n", msg);
    exit(1);
}

static int int_cmp(const void *a, const void *b) {
    int ia = *(const int *)a;
    int ib = *(const int *)b;
    if (ia < ib) return -1;
    if (ia > ib) return 1;
    return 0;
}

// ---------------------------------------------------------
// Mergesort (top-down)
// ---------------------------------------------------------

static void merge(int *arr, int *tmp, int left, int mid, int right) {
    int i = left;
    int j = mid;
    int k = left;

    while (i < mid && j < right) {
        if (arr[i] <= arr[j]) {
            tmp[k++] = arr[i++];
        } else {
            tmp[k++] = arr[j++];
        }
    }
    while (i < mid) {
        tmp[k++] = arr[i++];
    }
    while (j < right) {
        tmp[k++] = arr[j++];
    }
    for (i = left; i < right; ++i) {
        arr[i] = tmp[i];
    }
}

static void mergesort_rec(int *arr, int *tmp, int left, int right) {
    if (right - left <= 16) {
        // Small insertion sort base case for locality
        for (int i = left + 1; i < right; ++i) {
            int key = arr[i];
            int j = i - 1;
            while (j >= left && arr[j] > key) {
                arr[j + 1] = arr[j];
                --j;
            }
            arr[j + 1] = key;
        }
        return;
    }
    int mid = left + (right - left) / 2;
    mergesort_rec(arr, tmp, left, mid);
    mergesort_rec(arr, tmp, mid, right);
    merge(arr, tmp, left, mid, right);
}

static void mergesort_top(int *arr, int n) {
    int *tmp = (int *)malloc(n * sizeof(int));
    if (!tmp) die("malloc failed in mergesort");
    mergesort_rec(arr, tmp, 0, n);
    free(tmp);
}

// ---------------------------------------------------------
// Quicksort (simple recursive, 3-way partition-ish)
// ---------------------------------------------------------

static void quicksort_rec(int *arr, int left, int right) {
    if (right - left <= 16) {
        for (int i = left + 1; i <= right; ++i) {
            int key = arr[i];
            int j = i - 1;
            while (j >= left && arr[j] > key) {
                arr[j + 1] = arr[j];
                --j;
            }
            arr[j + 1] = key;
        }
        return;
    }

    int i = left;
    int j = right;
    int pivot = arr[left + (right - left) / 2];

    while (i <= j) {
        while (arr[i] < pivot) ++i;
        while (arr[j] > pivot) --j;
        if (i <= j) {
            int tmp = arr[i];
            arr[i] = arr[j];
            arr[j] = tmp;
            ++i;
            --j;
        }
    }

    if (left < j) quicksort_rec(arr, left, j);
    if (i < right) quicksort_rec(arr, i, right);
}

static void quicksort_top(int *arr, int n) {
    if (n > 0) quicksort_rec(arr, 0, n - 1);
}

// ---------------------------------------------------------
// Heapsort
// ---------------------------------------------------------

static void heapify(int *arr, int n, int i) {
    int largest = i;
    int l = 2 * i + 1;
    int r = 2 * i + 2;

    if (l < n && arr[l] > arr[largest])
        largest = l;
    if (r < n && arr[r] > arr[largest])
        largest = r;
    if (largest != i) {
        int tmp = arr[i];
        arr[i] = arr[largest];
        arr[largest] = tmp;
        heapify(arr, n, largest);
    }
}

static void heapsort_top(int *arr, int n) {
    // Build heap
    for (int i = n / 2 - 1; i >= 0; --i)
        heapify(arr, n, i);

    // Extract elements
    for (int i = n - 1; i > 0; --i) {
        int tmp = arr[0];
        arr[0] = arr[i];
        arr[i] = tmp;
        heapify(arr, i, 0);
    }
}

// ---------------------------------------------------------
// Main harness
// ---------------------------------------------------------

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <alg> <N>\n", argv[0]);
        fprintf(stderr, "  alg ∈ {mergesort, quicksort, heapsort}\n");
        return 1;
    }

    const char *alg = argv[1];
    int N = atoi(argv[2]);
    if (N <= 0) die("N must be positive");

    int *arr = (int *)malloc(N * sizeof(int));
    if (!arr) die("malloc failed");

    // Simple deterministic-ish seed for reproducibility
    srand(42);
    for (int i = 0; i < N; ++i) {
        arr[i] = rand();
    }

    if (strcmp(alg, "mergesort") == 0) {
        mergesort_top(arr, N);
    } else if (strcmp(alg, "quicksort") == 0) {
        quicksort_top(arr, N);
    } else if (strcmp(alg, "heapsort") == 0) {
        heapsort_top(arr, N);
    } else {
        fprintf(stderr, "Unknown algorithm '%s'\n", alg);
        free(arr);
        return 1;
    }

    // Optional: verify sorted (cheap correctness check)
    for (int i = 1; i < N; ++i) {
        if (arr[i] < arr[i - 1]) {
            fprintf(stderr, "Array not sorted correctly at index %d\n", i);
            free(arr);
            return 1;
        }
    }

    free(arr);
    return 0;
}