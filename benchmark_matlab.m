clear; clc; close all; format compact;
rng(42);

Ns  = [1e3, 1e4, 5e4, 1e5];
nq  = 1000;

T_qs       = zeros(size(Ns));
T_sort     = zeros(size(Ns));
T_bsearch  = zeros(size(Ns));
T_ismember = zeros(size(Ns));

for k = 1:numel(Ns)
    n = Ns(k);
    x = randn(n,1);
    x0 = x;

    T_qs(k)   = timeit(@() quicksort(x0));
    T_sort(k) = timeit(@() sort(x0));

    sx = sort(x0);

    hits   = sx(randi(n, nq/2, 1));
    misses = max(sx) + 1 + rand(nq/2,1);
    q      = [hits; misses];
    q      = q(randperm(nq));

    T_bsearch(k)  = timeit(@() batch_binary_search(sx, q));
    T_ismember(k) = timeit(@() ismember(q, sx));
end

f1 = figure('Visible','off');
plot(Ns, T_qs, '-o', Ns, T_sort, '-s', 'LineWidth',1.5, 'MarkerSize',6);
xlabel('Počet prvků n'); ylabel('Čas [s]');
title('Řazení: vlastní QuickSort vs. MATLAB sort');
legend('Vlastní QuickSort','MATLAB sort','Location','northwest');
grid on; set(gca,'XScale','log');
exportgraphics(f1, 'sorting_matlab.png', 'Resolution',160);
close(f1);

f2 = figure('Visible','off');
plot(Ns, T_bsearch, '-o', Ns, T_ismember, '-s', 'LineWidth',1.5, 'MarkerSize',6);
xlabel('Počet prvků n'); ylabel(sprintf('Čas [s] pro N_q = %d dotazů', nq));
title('Vyhledávání: vlastní Binary Search vs. MATLAB ismember');
legend('Vlastní Binary Search (1000 dotazů)','MATLAB ismember','Location','northwest');
grid on; set(gca,'XScale','log');
exportgraphics(f2, 'search_matlab.png', 'Resolution',160);
close(f2);

function y = quicksort(x)
    y = qs_rec(x, 1, numel(x));
end

function a = qs_rec(a, lo, hi)
    while lo < hi
        i = lo; j = hi;
        pivot = a(lo + floor((hi - lo)/2));
        while i <= j
            while a(i) < pivot, i = i + 1; end
            while a(j) > pivot, j = j - 1; end
            if i <= j
                tmp = a(i); a(i) = a(j); a(j) = tmp;
                i = i + 1; j = j - 1;
            end
        end
        if (j - lo) < (hi - i)
            if lo < j, a = qs_rec(a, lo, j); end
            lo = i;
        else
            if i < hi, a = qs_rec(a, i, hi); end
            hi = j;
        end
    end
end

function out = batch_binary_search(sx, q)
    m = numel(q);
    out = false(m,1);
    for t = 1:m
        out(t) = binary_search(sx, q(t)) ~= 0;
    end
end

function idx = binary_search(sx, val)
    lo = 1; hi = numel(sx);
    while lo <= hi
        mid = floor((lo + hi)/2);
        if sx(mid) == val
            idx = mid; return
        elseif sx(mid) < val
            lo = mid + 1;
        else
            hi = mid - 1;
        end
    end
    idx = 0;
end