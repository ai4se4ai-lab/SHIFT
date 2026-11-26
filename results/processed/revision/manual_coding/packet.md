# Blinded coding packet

Codebook: docs/protocol/manual-coding-codebook.md. `[W]` marks units retained by the witness; `>>>` marks the target unit.

## Item 1  (django__django-14608)

**Issue:** Add `nonform` CSS class for non form errors in FormSets Description (last modified by Ties Jan Hefting) Forms add the nonfield CSS class for non field errors in ErrorList instances. This is documented in a section on ​rendering form error messages. Similarly, in FormSets I'd expect to see the nonform CSS class added for non form errors. This would allow a custom ErrorList to make a distinction in form field errors, non field errors (forms) and non form errors (FormSets) when rendering error messages. Therefore I'd suggest to add this nonform CSS class and document it for developers to use.

>>> `u01` django/forms/formsets.py (line 335)
```
-         self._non_form_errors = self.error_class()

+         self._non_form_errors = self.error_class(error_class='nonform')

```
[W] `u02` django/forms/formsets.py (line 382)
```
-             self._non_form_errors = self.error_class(e.error_list)

+             self._non_form_errors = self.error_class(

+                 e.error_list,

+                 error_class='nonform'

+             )

```

## Item 2  (django__django-12858)

**Issue:** models.E015 is raised when ordering uses lookups that are not transforms. Description ./manage.py check SystemCheckError: System check identified some issues: ERRORS: app.Stock: (models.E015) 'ordering' refers to the nonexistent field, related field, or lookup 'supply__product__parent__isnull'. However this ordering works fine: >>> list(Stock.objects.order_by('supply__product__parent__isnull').values_list('pk', flat=True)[:5]) [1292, 1293, 1300, 1295, 1294] >>> list(Stock.objects.order_by('-supply__product__parent__isnull').values_list('pk', flat=True)[:5]) [108, 109, 110, 23, 107] I believe it was fine until #29408 was implemented. Stock.supply is a foreign key to Supply, Supply.product is a foreign key to Product, Product.parent is a ForeignKey('self', models.CASCADE, null=True)

[W] `u01` django/db/models/base.py (line 1749)
```
-                     if fld is None or fld.get_transform(part) is None:

+                     invalid_ordering = False

+                     if fld is None:

+                         invalid_ordering = True

+                     elif fld.get_transform(part) is None:

  ... (4 more lines)
```
[W] `u03` django/db/models/lookups.py (line 21)
```
+     # Allow some lookups to be used without an explicit RHS in contexts

+     # that only accept expressions (e.g. QuerySet.order_by()) by opting-in

+     # and providing a fixed RHS value.

+     can_use_as_transform = False

+     default_rhs = None

  ... (1 more lines)
```
[W] `u04` django/db/models/lookups.py (line 491)
```
+     can_use_as_transform = True

+     default_rhs = True

+ 

```
>>> `u05` django/db/models/sql/query.py (line 25)
```
- from django.db.models.expressions import BaseExpression, Col, F, OuterRef, Ref

+ from django.db.models.expressions import BaseExpression, Col, F, LookupExpression, OuterRef, Ref

```
`u06` django/db/models/sql/query.py (line 1187)
```
+ 

+         lookup_class = lhs.get_lookup(name)

+         if lookup_class and getattr(lookup_class, 'can_use_as_transform', False):

+             return LookupExpression(lhs, lookup_class, getattr(lookup_class, 'default_rhs', None))

+ 

  ... (4 more lines)
```
`u07` django/db/models/sql/query.py (line 1188)
```
-             output_field = lhs.output_field.__class__

-             suggested_lookups = difflib.get_close_matches(name, output_field.get_lookups())

-             if suggested_lookups:

-                 suggestion = ', perhaps you meant %s?' % ' or '.join(suggested_lookups)

-             else:

  ... (10 more lines)
```
(other omitted units, not shown: u02 django/db/models/expressions.py)

## Item 3  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

`u01` sympy/stats/crv_types.py (line 49)
```
-                    Lambda, Basic, lowergamma, erf, erfc, I)

+                    Lambda, Basic, lowergamma, erf, erfc, I, uppergamma, hyper)

```
`u02` sympy/stats/crv_types.py (line 135)
```
+ 

```
[W] `u03` sympy/stats/crv_types.py (line 155)
```
+     def _cdf(self, x):

+         from sympy import asin

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < a),

  ... (4 more lines)
```
`u04` sympy/stats/crv_types.py (line 180)
```
-     >>> from sympy.stats import Arcsin, density

+     >>> from sympy.stats import Arcsin, density, cdf

```
`u05` sympy/stats/crv_types.py (line 192)
```
+     >>> cdf(X)(z)

+     Piecewise((0, a > z),

+             (2*asin(sqrt((-a + z)/(-a + b)))/pi, b >= z),

+             (1, True))

+ 

  ... (1 more lines)
```
`u06` sympy/stats/crv_types.py (line 605)
```
-                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x>=0),

+                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x >= 0),

```
`u07` sympy/stats/crv_types.py (line 672)
```
+     def _cdf(self, x):

+         p, a, b = self.p, self.a, self.b

+         return Piecewise(((S.One + (S(x)/b)**-a)**-p, x>=0),

+                     (S.Zero, True))

+ 

```
>>> `u08` sympy/stats/crv_types.py (line 700)
```
-     >>> from sympy.stats import Dagum, density

+     >>> from sympy.stats import Dagum, density, cdf

```
`u09` sympy/stats/crv_types.py (line 713)
```
+     >>> cdf(X)(z)

+     Piecewise(((1 + (z/b)**(-a))**(-p), z >= 0), (0, True))

+ 

+ 

```
`u10` sympy/stats/crv_types.py (line 724)
```
+ 

```
`u11` sympy/stats/crv_types.py (line 788)
```
-     return rv(name, GammaDistribution, (k, 1/l))

+     return rv(name, GammaDistribution, (k, S.One/l))

```
`u12` sympy/stats/crv_types.py (line 811)
```
-                 (S.One - exp(-self.rate*x), x>=0),

+                 (S.One - exp(-self.rate*x), x >= 0),

```
`u13` sympy/stats/crv_types.py (line 1044)
```
+     def _cdf(self, x):

+         a, s, m = self.a, self.s, self.m

+         return Piecewise((exp(-((x-m)/s)**(-a)), x >= m),

+                         (S.Zero, True))

+ 

```
`u14` sympy/stats/crv_types.py (line 1071)
```
-     >>> from sympy.stats import Frechet, density, E, std

+     >>> from sympy.stats import Frechet, density, E, std, cdf

```
`u15` sympy/stats/crv_types.py (line 1084)
```
+     >>> cdf(X)(z)

+      Piecewise((exp(-((-m + z)/s)**(-a)), m <= z), (0, True))

+ 

```
`u16` sympy/stats/crv_types.py (line 1113)
```
+     def _cdf(self, x):

+         k, theta = self.k, self.theta

+         return Piecewise(

+                     (lowergamma(k, S(x)/theta)/gamma(k), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u17` sympy/stats/crv_types.py (line 1188)
```
+ 

```
`u18` sympy/stats/crv_types.py (line 1202)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise((uppergamma(a,b/x)/gamma(a), x > 0),

+                         (S.Zero, True))

+ 

  ... (1 more lines)
```
`u19` sympy/stats/crv_types.py (line 1246)
```
+     >>> cdf(X)(z)

+     Piecewise((uppergamma(a, b/z)/gamma(a), z > 0), (0, True))

+ 

+ 

```
`u20` sympy/stats/crv_types.py (line 1257)
```
+ 

```
`u21` sympy/stats/crv_types.py (line 1325)
```
+ 

```
`u22` sympy/stats/crv_types.py (line 1373)
```
+ 

```
`u23` sympy/stats/crv_types.py (line 1387)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < S.Zero),

+             (1 - (1 - x**a)**b, x <= S.One),

  ... (3 more lines)
```
`u24` sympy/stats/crv_types.py (line 1412)
```
-     >>> from sympy.stats import Kumaraswamy, density, E, variance

+     >>> from sympy.stats import Kumaraswamy, density, E, variance, cdf

```
`u25` sympy/stats/crv_types.py (line 1427)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0),

+             (-(-z**a + 1)**b + 1, z <= 1),

+             (1, True))

```
`u26` sympy/stats/crv_types.py (line 1447)
```
+     def _cdf(self, x):

+         mu, b = self.mu, self.b

+         return Piecewise(

+                     (S.Half*exp((x - mu)/b), x < mu),

+                     (S.One - S.Half*exp(-(x - mu)/b), x >= mu)

  ... (2 more lines)
```
`u27` sympy/stats/crv_types.py (line 1471)
```
-     >>> from sympy.stats import Laplace, density

+     >>> from sympy.stats import Laplace, density, cdf

```
`u28` sympy/stats/crv_types.py (line 1483)
```
+     >>> cdf(X)(z)

+     Piecewise((exp((-mu + z)/b)/2, mu > z),

+             (-exp((mu - z)/b)/2 + 1, True))

+ 

```
`u29` sympy/stats/crv_types.py (line 1503)
```
+     def _cdf(self, x):

+         mu, s = self.mu, self.s

+         return S.One/(1 + exp(-(x - mu)/s))

+ 

```
`u30` sympy/stats/crv_types.py (line 1527)
```
-     >>> from sympy.stats import Logistic, density

+     >>> from sympy.stats import Logistic, density, cdf

```
`u31` sympy/stats/crv_types.py (line 1539)
```
+     >>> cdf(X)(z)

+     1/(exp((mu - z)/s) + 1)

+ 

```
`u32` sympy/stats/crv_types.py (line 1567)
```
-                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x>0),

+                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x > 0),

```
`u33` sympy/stats/crv_types.py (line 1713)
```
+     def _cdf(self, x):

+         mu, omega = self.mu, self.omega

+         return Piecewise(

+                     (lowergamma(mu, (mu/omega)*x**2)/gamma(mu), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u34` sympy/stats/crv_types.py (line 1740)
```
-     >>> from sympy.stats import Nakagami, density, E, variance

+     >>> from sympy.stats import Nakagami, density, E, variance, cdf

```
`u35` sympy/stats/crv_types.py (line 1769)
```
+     >>> cdf(X)(z)

+     Piecewise((lowergamma(mu, mu*z**2/omega)/gamma(mu), z > 0),

+             (0, True))

+ 

+ 

```
`u36` sympy/stats/crv_types.py (line 1948)
```
+ 

```
`u37` sympy/stats/crv_types.py (line 2039)
```
+ 

```
`u38` sympy/stats/crv_types.py (line 2229)
```
+     def _cdf(self, x):

+         nu = self.nu

+         return S.Half + x*gamma((nu+1)/2)*hyper((S.Half, (nu+1)/2),

+                                 (S(3)/2,), -x**2/nu)/(sqrt(pi*nu)*gamma(nu/2))

+ 

```
`u39` sympy/stats/crv_types.py (line 2254)
```
-     >>> from sympy.stats import StudentT, density, E, variance

+     >>> from sympy.stats import StudentT, density, E, variance, cdf

```
`u40` sympy/stats/crv_types.py (line 2276)
```
+     >>> cdf(X)(z)

+     1/2 + z*gamma(nu/2 + 1/2)*hyper((1/2, nu/2 + 1/2), (3/2,),

+                                 -z**2/nu)/(sqrt(pi)*sqrt(nu)*gamma(nu/2))

+ 

+ 

```
`u41` sympy/stats/crv_types.py (line 2288)
```
+ 

```
`u42` sympy/stats/crv_types.py (line 2299)
```
+ 

```
`u43` sympy/stats/crv_types.py (line 2556)
```
+     def _cdf(self, x):

+         n = self.n

+         k = Dummy("k")

+         return Piecewise((S.Zero, x < 0),

+                         (1/factorial(n)*Sum((-1)**k*binomial(n, k)*(x - k)**(n),

  ... (2 more lines)
```
`u44` sympy/stats/crv_types.py (line 2584)
```
-     >>> from sympy.stats import UniformSum, density

+     >>> from sympy.stats import UniformSum, density, cdf

```
`u45` sympy/stats/crv_types.py (line 2605)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0), (Sum((-1)**_k*(-_k + z)**n*binomial(n, _k),

+                     (_k, 0, floor(z)))/factorial(n), n >= z), (1, True))

+ 

+ 

  ... (7 more lines)
```

## Item 4  (django__django-11276)

**Issue:** Use Python stdlib html.escape() to in django.utils.html.escape() Description The function django.utils.html.escape() partially duplicates the Python stdlib function html.escape(). We can replace this duplication with wider community developed version. html.escape() has been available since Python 3.2: ​https://docs.python.org/3/library/html.html#html.escape This function is also faster than Django's. As Python bug ​https://bugs.python.org/issue18020 concludes, using .replace() can be faster than .translate(). This function gets called numerous times when rendering templates. After making the change locally, I saw the following improvement: master: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 50000 loops, best of 5: 4.03 usec per loop branch: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 100000 loops, best of 5: 2.45 u

[W] `u01` django/utils/html.py (line 2)
```
+ import html

```
>>> `u02` django/utils/html.py (line 26)
```
- _html_escapes = {

-     ord('&'): '&amp;',

-     ord('<'): '&lt;',

-     ord('>'): '&gt;',

-     ord('"'): '&quot;',

-     ord("'"): '&#39;',

- }

- 

- 

```
[W] `u03` django/utils/html.py (line 45)
```
-     return mark_safe(str(text).translate(_html_escapes))

+     return mark_safe(html.escape(str(text)))

```
`u04` django/utils/html.py (line 268)
```
-             '&gt;', '>').replace('&quot;', '"').replace('&#39;', "'")

+             '&gt;', '>').replace('&quot;', '"').replace('&#39;', "'").replace('&#x27;', "'")

```

## Item 5  (django__django-14053)

**Issue:** HashedFilesMixin's post_process() yields multiple times for the same file Description As part of fixing #24452, the implementation of HashedFilesMixin (used by both ManifestStaticFilesStorage and CachedStaticFilesStorage) was changed such that it performs several passes against the found files, therefore ensuring that nested references between the files are correctly handled. Performing these several passes is both necessary and not a problem in itself, however at present post_process() returns (via yield) the same original filename multiple times back to collectstatic's collect(). For example using Django 1.11.5 with the contrib.admin app enabled: $ ./manage.py collectstatic --noinput | grep 'admin/css/base.css' Copying '/home/vagrant/python/lib/python2.7/site-packages/django/contrib/admin/static/admin/css/base.css' Post-processed 'admin/css/base.css' as 'admin/css/base.31652d31b392.css

[W] `u01` django/contrib/staticfiles/storage.py (line 230)
```
+         results = {}

```
[W] `u02` django/contrib/staticfiles/storage.py (line 231)
```
-             yield name, hashed_name, processed

+             if isinstance(processed, Exception):

+                 yield name, hashed_name, processed

+             else:

+                 results[name] = (hashed_name, processed)

```
>>> `u03` django/contrib/staticfiles/storage.py (line 238)
```
-                 yield name, hashed_name, processed

+                 if isinstance(processed, Exception):

+                     yield name, hashed_name, processed

+                 else:

+                     # Update result for this file (keep latest hashed_name, combine processed flags)

+                     if name in results:

+                         old_hash, old_processed = results[name]

+                         results[name] = (hashed_name, old_processed or processed)

+                     else:

+                         results[name] = (hashed_name, processed)

```
`u04` django/contrib/staticfiles/storage.py (line 247)
```
+         # Yield accumulated results

+         for name, (hashed_name, processed) in results.items():

+             yield name, hashed_name, processed

+ 

```
`u05` django/contrib/staticfiles/storage.py (line 250)
```
+ 

```

## Item 6  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

`u01` sympy/combinatorics/permutations.py (line 168)
```
+ 

```
>>> `u02` sympy/combinatorics/permutations.py (line 212)
```
+ 

```
`u03` sympy/combinatorics/permutations.py (line 463)
```
+ 

```
[W] `u04` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u05` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u06` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

+             if isinstance(a, cls):  # g

```
[W] `u07` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
`u08` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u09` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
`u10` sympy/combinatorics/permutations.py (line 880)
```
- 

```
`u11` sympy/combinatorics/permutations.py (line 920)
```
-         size = len(aform)

-         obj = Basic.__new__(cls, aform)

-         obj._array_form = aform

-         obj._size = size

-         return obj

```
[W] `u12` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+         return cls._af_new(aform)

+ 

+     @classmethod

  ... (1 more lines)
```
[W] `u13` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u14` sympy/combinatorics/permutations.py (line 1161)
```
-         rv = Perm.unrank_lex(self.size, rank)

+         rv = self.unrank_lex(self.size, rank)

```
`u15` sympy/combinatorics/permutations.py (line 1221)
```
-     @staticmethod

-     def rmul_with_af(*args):

+     @classmethod

+     def rmul_with_af(cls, *args):

```
`u16` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

+         rv = cls._af_new(_af_rmuln(*a))

```
`u17` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         return self._af_new(_af_rmul(a, b))

```
`u18` sympy/combinatorics/permutations.py (line 1240)
```
-         """This is needed to coerse other to Permutation in rmul."""

-         return Perm(other)*self

+         """This is needed to coerce other to Permutation in rmul."""

+         cls = type(self)

+         return cls(other)*self

```
[W] `u19` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
`u20` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u22` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
[W] `u23` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u24` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u25` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return self._af_new(id_perm)

```
`u26` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return self.unrank_nonlex(self.size, r + 1)

```
[W] `u27` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u28` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u29` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u30` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u31` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
`u32` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls(perm)

```
[W] `u33` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u34` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u35` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u36` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u37` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
`u38` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 7  (sympy__sympy-12419)

**Issue:** Sum of the elements of an identity matrix is zero I think this is a bug. I created a matrix by M.T * M under an assumption that M is orthogonal. SymPy successfully recognized that the result is an identity matrix. I tested its identity-ness by element-wise, queries, and sum of the diagonal elements and received expected results. However, when I attempt to evaluate the total sum of the elements the result was 0 while 'n' is expected. ``` from sympy import * from sympy import Q as Query n = Symbol('n', integer=True, positive=True) i, j = symbols('i j', integer=True) M = MatrixSymbol('M', n, n) e = None with assuming(Query.orthogonal(M)): e = refine((M.T * M).doit()) # Correct: M.T * M is an identity matrix. print(e, e[0, 0], e[0, 1], e[1, 0], e[1, 1]) # Correct: The output is True True print(ask(Query.diagonal(e)), ask(Query.integer_elements(e))) # Correct: The sum of the diagonal elements

[W] `u03` sympy/matrices/expressions/matexpr.py (line 2)
```
+ from sympy.functions.special.tensor_functions import KroneckerDelta

```
[W] `u04` sympy/matrices/expressions/matexpr.py (line 480)
```
-         else:

-             return S.Zero

+         return KroneckerDelta(i, j)

```
`u13` sympy/tensor/array/ndim_array.py (line 102)
```
-         if isinstance(value, (collections.Iterable, MatrixBase, NDimArray)):

+         if isinstance(value, (collections.abc.Iterable, MatrixBase, NDimArray)):

```
>>> `u14` sympy/tensor/array/ndim_array.py (line 108)
```
-             if not isinstance(pointer, collections.Iterable):

+             if not isinstance(pointer, collections.abc.Iterable):

```
`u15` sympy/tensor/array/ndim_array.py (line 133)
```
-         elif shape is None and isinstance(iterable, collections.Iterable):

+         elif shape is None and isinstance(iterable, collections.abc.Iterable):

```
`u16` sympy/tensor/array/ndim_array.py (line 311)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
`u17` sympy/tensor/array/ndim_array.py (line 320)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
`u18` sympy/tensor/array/ndim_array.py (line 329)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u05 sympy/matrices/matrices.py; u06 sympy/matrices/sparse.py; u07 sympy/matrices/tests/test_matrices.py; u08 sympy/physics/mechanics/linearize.py; u09 sympy/plotting/plot.py; u10 sympy/printing/conventions.py; u11 sympy/tensor/array/arrayop.py; u12 sympy/tensor/array/arrayop.py; u19 sympy/tensor/indexed.py)

## Item 8  (sympy__sympy-13852)

**Issue:** Add evaluation for polylog ``` In [1]: polylog(2, Rational(1,2)) Out[1]: polylog(2, 1/2) In [2]: polylog(2, Rational(1,2)).expand(func=True) Out[2]: polylog(2, 1/2) The answer should be -log(2)**2/2 + pi**2/12 In [11]: print(nsimplify(expand_func(polylog(2, Rational(1,2))).evalf(), [pi**2, log(2)**2])) -log(2)**2/2 + pi**2/12 ``` Original issue for #7132: http://code.google.com/p/sympy/issues/detail?id=4033 Original author: https://code.google.com/u/asmeurer@gmail.com/ Why does the expansion of polylog(1, z) have exp_polar(-I*pi)? I don't see a reason for exp_polar here: ``` >>> expand_func(polylog(1, z)) -log(z*exp_polar(-I*pi) + 1) ``` To my understanding, `polylog(1, z)` and `-log(1-z)` are exactly the same function for all purposes. They agree for |z|<1 by their power series definition. Both are branched at 1 in the same way. The mpmath evaluation implements their branch cuts consist

[W] `u01` sympy/functions/special/zeta_functions.py (line 3)
```
- from sympy.core import Function, S, sympify, pi

+ from sympy.core import Function, S, sympify, pi, I

```
[W] `u02` sympy/functions/special/zeta_functions.py (line 8)
```
- 

+ from sympy.functions.elementary.miscellaneous import sqrt

```
`u03` sympy/functions/special/zeta_functions.py (line 255)
```
-     -log(z*exp_polar(-I*pi) + 1)

+     -log(-z + 1)

```
[W] `u04` sympy/functions/special/zeta_functions.py (line 278)
```
-             return 0

+             return S.Zero

+         elif s == 2:

+             if z == S.Half:

+                 return pi**2/12 - log(2)**2/2

  ... (17 more lines)
```
>>> `u05` sympy/functions/special/zeta_functions.py (line 293)
```
-             return -log(1 + exp_polar(-I*pi)*z)

+             return -log(1 - z)

```

## Item 9  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u03` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u04` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u05` sympy/core/expr.py (line 250)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u06` sympy/core/expr.py (line 272)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
>>> `u07` sympy/core/expr.py (line 294)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u08` sympy/core/expr.py (line 316)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u14` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
[W] `u19` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u20` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
[W] `u25` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
[W] `u39` sympy/core/numbers.py (line 3350)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u09 sympy/core/numbers.py; u10 sympy/core/numbers.py; u11 sympy/core/numbers.py; u12 sympy/core/numbers.py; u15 sympy/core/numbers.py; u16 sympy/core/numbers.py; u17 sympy/core/numbers.py; u18 sympy/core/numbers.py; u21 sympy/core/numbers.py; u22 sympy/core/numbers.py; u23 sympy/core/numbers.py; u24 sympy/core/numbers.py; u26 sympy/core/numbers.py; u27 sympy/core/numbers.py; u28 sympy/core/numbers.py; u29 sympy/core/numbers.py; u30 sympy/core/numbers.py; u31 sympy/core/numbers.py; u32 sympy/core/numbers.py; u33 sympy/core/numbers.p)

## Item 10  (sympy__sympy-20154)

**Issue:** partitions() reusing the output dictionaries The partitions() iterator in sympy.utilities.iterables reuses the output dictionaries. There is a caveat about it in the docstring. I'm wondering if it's really that important for it to do this. It shouldn't be that much of a performance loss to copy the dictionary before yielding it. This behavior is very confusing. It means that something as simple as list(partitions()) will give an apparently wrong result. And it can lead to much more subtle bugs if the partitions are used in a nontrivial way.

`u01` sympy/utilities/iterables.py (line 1740)
```
-     Note that the _same_ dictionary object is returned each time.

-     This is for speed:  generating each partition goes quickly,

-     taking constant time, independent of n.

+     Each partition is a new dictionary.

```
`u02` sympy/utilities/iterables.py (line 1745)
```
-     [{1: 6}, {1: 6}, {1: 6}, {1: 6}]

- 

-     If you want to build a list of the returned dictionaries then

-     make a copy of them:

- 

  ... (1 more lines)
```
>>> `u03` sympy/utilities/iterables.py (line 1752)
```
-     >>> [(M, p.copy()) for M, p in partitions(6, k=2, size=True)]  # doctest: +SKIP

+     >>> [(M, p) for M, p in partitions(6, k=2, size=True)]

```
`u04` sympy/utilities/iterables.py (line 1754)
```
- 

```
`u05` sympy/utilities/iterables.py (line 1804)
```
-         yield sum(ms.values()), ms

+         yield sum(ms.values()), ms.copy()

```
[W] `u06` sympy/utilities/iterables.py (line 1806)
```
-         yield ms

+         yield ms.copy()

```
`u07` sympy/utilities/iterables.py (line 1844)
```
-             yield sum(ms.values()), ms

+             yield sum(ms.values()), ms.copy()

```
[W] `u08` sympy/utilities/iterables.py (line 1846)
```
-             yield ms

+             yield ms.copy()

```
`u09` sympy/utilities/iterables.py (line 1858)
```
-         partitions are generated *in place* (see examples).

+         partitions are generated as new lists (see examples).

```
`u10` sympy/utilities/iterables.py (line 1890)
```
-     When ``m`` is given, a given list objects will be used more than

-     once for speed reasons so you will not see the correct partitions

-     unless you make a copy of each as it is generated:

+     Each partition is a new list.

```
`u11` sympy/utilities/iterables.py (line 1895)
```
-     [[1, 1, 1], [1, 1, 1], [1, 1, 1], [2, 2, 2]]

-     >>> [list(p) for p in ordered_partitions(7, 3)]

```
`u12` sympy/utilities/iterables.py (line 1899)
```
+ 

```
`u13` sympy/utilities/iterables.py (line 1970)
```
-                     yield a

+                     yield a.copy()

```
`u14` sympy/utilities/iterables.py (line 1975)
```
-                     yield a

+                     yield a.copy()

```
`u15` sympy/utilities/iterables.py (line 1981)
```
-                         yield a

+                         yield a.copy()

```

## Item 11  (sympy__sympy-15017)

**Issue:** `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).size 1 ``` This was tested in sympy 1.2-rc1 running in Python 3.6.6 `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).si

[W] `u01` sympy/tensor/array/dense_ndim_array.py (line 151)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 1

```
`u02` sympy/tensor/array/dense_ndim_array.py (line 176)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 1

```
>>> `u03` sympy/tensor/array/sparse_ndim_array.py (line 132)
```
-         loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 1

```
`u04` sympy/tensor/array/sparse_ndim_array.py (line 169)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 1

```

## Item 12  (sympy__sympy-14531)

**Issue:** StrPrinter setting are not respected by certain subexpressions For example, ``` >>> sstr(x + S(1)/2, sympy_integers=True) 'x + S(1)/2' >>> sstr(Eq(x, S(1)/2), sympy_integers=True) 'Eq(x, 1/2)' ``` The first output is correct, the second is not: the setting was ignored. Another example: ``` >>> sstr(Limit(x, x, S(1)/2), sympy_integers=True) 'Limit(x, x, 1/2)' ``` instead of the expected `Limit(x, x, S(1)/2)`. This also affects code generation: ``` >>> python(Eq(x, y)) 'e = Eq(x, y)' ``` instead of the expected `x = Symbol('x')\ny = Symbol('y')\ne = Eq(x, y)`. (Strangely, this behavior is asserted by a test.) A fix is forthcoming.

`u02` sympy/printing/str.py (line 88)
```
-         return '%s(%s)' % (expr.func, expr.arg)

+         return '%s(%s)' % (self._print(expr.func), self._print(expr.arg))

```
>>> `u03` sympy/printing/str.py (line 143)
```
-         return '(%s, %s)' % (expr.expr, expr.cond)

+         return '(%s, %s)' % (self._print(expr.expr), self._print(expr.cond))

```
`u04` sympy/printing/str.py (line 195)
```
-         return fin.format(**{'a': a, 'b': b, 'm': m})

+         return fin.format(**{'a': self._print(a), 'b': self._print(b), 'm': m})

```
`u05` sympy/printing/str.py (line 206)
```
-             return "Lambda(%s, %s)" % (args.args[0], expr)

+             return "Lambda(%s, %s)" % (self._print(args.args[0]), self._print(expr))

```
`u06` sympy/printing/str.py (line 209)
```
-             return "Lambda((%s), %s)" % (arg_string, expr)

+             return "Lambda((%s), %s)" % (arg_string, self._print(expr))

```
[W] `u07` sympy/printing/str.py (line 217)
```
+         e, z, z0 = map(self._print, (e, z, z0))

```
`u08` sympy/printing/str.py (line 343)
```
-         return "Normal(%s, %s)" % (expr.mu, expr.sigma)

+         return "Normal(%s, %s)" % (self._print(expr.mu), self._print(expr.sigma))

```
[W] `u09` sympy/printing/str.py (line 632)
```
-             return '%s(%s, %s)' % (charmap[expr.rel_op], expr.lhs, expr.rhs)

+             return '%s(%s, %s)' % (charmap[expr.rel_op], self._print(expr.lhs), self._print(expr.rhs))

```
`u10` sympy/printing/str.py (line 724)
```
-         return "Uniform(%s, %s)" % (expr.a, expr.b)

+         return "Uniform(%s, %s)" % (self._print(expr.a), self._print(expr.b))

```
(other omitted units, not shown: u01 sympy/__init__.py)

## Item 13  (django__django-15161)

**Issue:** Use simplified paths for deconstruct of expressions Description Previously F() deconstructed to: django.db.models.expressions.F(). But since it can also be imported from django.db.models, ​PR #14047 changed it to deconstruct to django.db.models.F(). This simplifies generated migration code where it will be referenced only as from django.db import models / models.F(). As Mariusz pointed out on the PR, the same technique can be applied to other expressions, further simplifying generated migrations.

`u01` django/db/models/expressions.py (line 392)
```
- @deconstructible

+ @deconstructible(path='django.db.models.Expression')

```
`u02` django/db/models/expressions.py (line 641)
```
+ @deconstructible(path='django.db.models.OuterRef')

```
[W] `u03` django/db/models/expressions.py (line 653)
```
+ @deconstructible(path='django.db.models.Func')

```
[W] `u04` django/db/models/expressions.py (line 733)
```
+ @deconstructible(path='django.db.models.Value')

```
>>> `u05` django/db/models/expressions.py (line 914)
```
+ @deconstructible(path='django.db.models.ExpressionList')

```
[W] `u06` django/db/models/expressions.py (line 955)
```
+ @deconstructible(path='django.db.models.ExpressionWrapper')

```
[W] `u07` django/db/models/expressions.py (line 987)
```
+ @deconstructible(path='django.db.models.When')

```
[W] `u08` django/db/models/expressions.py (line 1054)
```
+ @deconstructible(path='django.db.models.Case')

```
[W] `u09` django/db/models/expressions.py (line 1227)
```
+ @deconstructible(path='django.db.models.OrderBy')

```
`u10` django/db/models/expressions.py (line 1309)
```
+ @deconstructible(path='django.db.models.Window')

```
`u11` django/db/models/expressions.py (line 1414)
```
+ @deconstructible(path='django.db.models.WindowFrame')

```
`u12` django/db/models/expressions.py (line 1473)
```
+ @deconstructible(path='django.db.models.RowRange')

```
`u13` django/db/models/expressions.py (line 1480)
```
+ @deconstructible(path='django.db.models.ValueRange')

```

## Item 14  (sympy__sympy-13974)

**Issue:** Evaluating powers of `TensorProduct` Powers of tensor product expressions are not possible to evaluate with either `expand(tensorproduct=True)` method nor the `tensor_product_simp`function. This is an example session showing the issue ``` In [1]: from sympy import * from sympy.physics.quantum import TensorProduct as tp from sympy.physics.quantum import tensor_product_simp as tps from sympy.physics.paulialgebra import Pauli a = Symbol('a', commutative=False) In [2]: t1 = tp(1,1)*tp(1,1) t1 Out[2]: 1x1**2 In [3]: tps(t1) Out[3]: 1x1**2 In [4]: t1.expand(tensorproduct=True) Out[4]: 1x1**2 In [5]: tps(tp(1,1)*tp(1,a)).subs(a, 1) Out[5]: 1x1 In [6]: t2 = tp(1,Pauli(3))*tp(1,Pauli(3)) t2 Out[6]: 1xsigma3**2 In [7]: tps(t2) Out[7]: 1xsigma3**2 In [8]: t2.expand(tensorproduct=True) Out[8]: 1xsigma3**2 In [9]: tps(tp(1,Pauli(3))*tp(1,a)).subs(a, Pauli(3)) Out[9]: 1x1 ``` where `[5]` and `[9]` sho

`u01` sympy/physics/quantum/tensorproduct.py (line 20)
```
+ 

```
`u02` sympy/physics/quantum/tensorproduct.py (line 312)
```
-     # TensorProducts, like an Add, Pow, Commutator, etc.

+     # TensorProducts, like an Add, Commutator, etc.

```
[W] `u03` sympy/physics/quantum/tensorproduct.py (line 318)
```
-     if n_nc == 0 or n_nc == 1:

+     if n_nc == 0:

+         return e

+     elif n_nc == 1:

+         if isinstance(nc_part[0], Pow):

  ... (1 more lines)
```
[W] `u04` sympy/physics/quantum/tensorproduct.py (line 323)
```
-             raise TypeError('TensorProduct expected, got: %r' % current)

+             if isinstance(current, Pow):

+                 if isinstance(current.base, TensorProduct):

+                     current = tensor_product_simp_Pow(current)

+             else:

  ... (1 more lines)
```
>>> `u05` sympy/physics/quantum/tensorproduct.py (line 337)
```
-                 # this won't quite work as we don't want next in the

-                 # TensorProduct

-                 for i in range(len(new_args)):

-                     new_args[i] = new_args[i] * next

+                 if isinstance(next, Pow):

+                     if isinstance(next.base, TensorProduct):

+                         new_tp = tensor_product_simp_Pow(next)

+                         for i in range(len(new_args)):

+                             new_args[i] = new_args[i] * new_tp.args[i]

+                     else:

+                         raise TypeError('TensorProduct expected, got: %r' % next)

+                 else:

+                     raise TypeError('TensorProduct expected, got: %r' % next)

```
`u06` sympy/physics/quantum/tensorproduct.py (line 343)
```
+     elif e.has(Pow):

+         new_args = [ tensor_product_simp_Pow(nc) for nc in nc_part ]

+         return tensor_product_simp_Mul(Mul(*c_part) * TensorProduct(*new_args))

```
[W] `u07` sympy/physics/quantum/tensorproduct.py (line 346)
```
+ def tensor_product_simp_Pow(e):

+     """Evaluates ``Pow`` expressions whose base is ``TensorProduct``"""

+     if not isinstance(e, Pow):

+         return e

+ 

  ... (4 more lines)
```
[W] `u08` sympy/physics/quantum/tensorproduct.py (line 384)
```
-         return tensor_product_simp(e.base) ** e.exp

+         if isinstance(e.base, TensorProduct):

+             return tensor_product_simp_Pow(e)

+         else:

+             return tensor_product_simp(e.base) ** e.exp

```

## Item 15  (sympy__sympy-13372)

**Issue:** UnboundLocalError in evalf ``` >>> Mul(x, Max(0, y), evaluate=False).evalf() x*Max(0, y) >>> Mul(Max(0, y), x, evaluate=False).evalf() Traceback (most recent call last): File "./sympy/core/evalf.py", line 1285, in evalf rf = evalf_table[x.func] KeyError: Max During handling of the above exception, another exception occurred: Traceback (most recent call last): File "<stdin>", line 1, in <module> File "./sympy/core/evalf.py", line 1394, in evalf result = evalf(self, prec + 4, options) File "./sympy/core/evalf.py", line 1286, in evalf r = rf(x, prec, options) File "./sympy/core/evalf.py", line 538, in evalf_mul arg = evalf(arg, prec, options) File "./sympy/core/evalf.py", line 1308, in evalf r = re, im, reprec, imprec UnboundLocalError: local variable 'reprec' referenced before assignment ``` I found this after changing the order of Mul args in https://github.com/sympy/sympy/pull/13059. Bas

[W] `u01` sympy/core/evalf.py (line 1303)
```
+             else:

+                 raise NotImplementedError

```
>>> `u02` sympy/core/evalf.py (line 1309)
```
+             else:

+                 raise NotImplementedError

```

## Item 16  (sympy__sympy-16597)

**Issue:** a.is_even does not imply a.is_finite I'm not sure what the right answer is here: ```julia In [1]: m = Symbol('m', even=True) In [2]: m.is_finite In [3]: print(m.is_finite) None ``` I would expect that a number should be finite before it can be even.

`u05` sympy/assumptions/ask_generated.py (line 27)
```
+         Q.finite | ~Q.algebraic,

+         Q.finite | ~Q.irrational,

+         Q.finite | ~Q.rational,

+         Q.finite | ~Q.transcendental,

```
`u06` sympy/assumptions/ask_generated.py (line 72)
```
-         Q.algebraic | Q.transcendental | ~Q.complex,

```
`u07` sympy/assumptions/ask_generated.py (line 75)
```
-         Q.irrational | Q.rational | ~Q.real,

```
`u08` sympy/assumptions/ask_generated.py (line 84)
```
-         Q.composite | Q.prime | ~Q.integer | ~Q.positive

+         Q.algebraic | Q.transcendental | ~Q.complex | ~Q.finite,

+         Q.composite | Q.prime | ~Q.integer | ~Q.positive,

+         Q.irrational | Q.rational | ~Q.finite | ~Q.real

```
`u09` sympy/assumptions/ask_generated.py (line 91)
```
-         Q.algebraic: set([Q.algebraic, Q.complex]),

+         Q.algebraic: set([Q.algebraic, Q.complex, Q.finite]),

```
`u10` sympy/assumptions/ask_generated.py (line 100)
```
-         Q.hermitian, Q.integer, Q.rational, Q.real]),

+         Q.finite, Q.hermitian, Q.integer, Q.rational, Q.real]),

```
`u11` sympy/assumptions/ask_generated.py (line 107)
```
-         Q.integer: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.rational, Q.real]),

+         Q.integer: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.integer, Q.rational, Q.real]),

```
`u12` sympy/assumptions/ask_generated.py (line 112)
```
-         Q.irrational: set([Q.complex, Q.extended_real, Q.hermitian,

+         Q.irrational: set([Q.complex, Q.extended_real, Q.finite, Q.hermitian,

```
>>> `u13` sympy/assumptions/ask_generated.py (line 125)
```
-         Q.odd: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.nonzero, Q.odd, Q.rational, Q.real]),

+         Q.odd: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.integer, Q.nonzero, Q.odd, Q.rational, Q.real]),

```
`u14` sympy/assumptions/ask_generated.py (line 133)
```
-         Q.prime: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.nonnegative, Q.nonzero, Q.positive, Q.prime,

-         Q.rational, Q.real]),

-         Q.rational: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.rational, Q.real]),

  ... (5 more lines)
```
`u15` sympy/assumptions/ask_generated.py (line 143)
```
-         Q.transcendental: set([Q.complex, Q.transcendental]),

+         Q.transcendental: set([Q.complex, Q.finite, Q.transcendental]),

```
`u16` sympy/assumptions/ask_generated.py (line 150)
```
-         Q.hermitian, Q.integer, Q.nonnegative, Q.nonpositive,

-         Q.rational, Q.real, Q.zero]),

+         Q.finite, Q.hermitian, Q.integer, Q.nonnegative,

+         Q.nonpositive, Q.rational, Q.real, Q.zero]),

```
[W] `u18` sympy/core/assumptions.py (line 167)
```
-     'algebraic      ->  complex',

+     'algebraic      ->  complex & finite',

```
[W] `u19` sympy/core/assumptions.py (line 178)
```
-     'transcendental ==  complex & !algebraic',

+     'transcendental ==  complex & !algebraic & finite',

```
[W] `u20` sympy/core/assumptions.py (line 193)
```
-     'irrational     ==  real & !rational',

+     'irrational     ==  real & !rational & finite',

```
(other omitted units, not shown: u01 sympy/assumptions/ask.py; u02 sympy/assumptions/ask.py; u03 sympy/assumptions/ask.py; u04 sympy/assumptions/ask.py; u17 sympy/core/assumptions.py; u21 sympy/core/power.py; u22 sympy/core/power.py; u23 sympy/printing/tree.py; u24 sympy/printing/tree.py; u25 sympy/printing/tree.py; u26 sympy/printing/tree.py; u27 sympy/tensor/indexed.py)

## Item 17  (django__django-15037)

**Issue:** Foreign key to a specific field is not handled in inspectdb Description (last modified by Tim Graham) if you have a DB like that CREATE TABLE foo ( id serial primary key, other_id int UNIQUE); CREATE TABLE bar ( id serial primary key, other_id int, constraint myconst FOREIGN KEY(other_id) references foo(other_id) ); the generated model for the bar table will have the other_id be a FK to foo and not foo(other_id). I'm attaching a potential fix for this. Sorry I had no time for the UTs.

[W] `u01` django/core/management/commands/inspectdb.py (line 122)
```
+                         ref_db_column, ref_db_table = relations[column_name]

+                         if ref_db_table == table_name:

+                             ref_pk_column = primary_key_column

+                         else:

+                             ref_pk_column = connection.introspection.get_primary_key_column(cursor, ref_db_table)

  ... (2 more lines)
```
>>> `u02` django/core/management/commands/inspectdb.py (line 123)
```
-                             "self" if relations[column_name][1] == table_name

-                             else table2model(relations[column_name][1])

+                             "self" if ref_db_table == table_name

+                             else table2model(ref_db_table)

```

## Item 18  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

`u01` sympy/stats/crv_types.py (line 49)
```
-                    Lambda, Basic, lowergamma, erf, erfc, I)

+                    Lambda, Basic, lowergamma, erf, erfc, I, uppergamma, hyper)

```
`u02` sympy/stats/crv_types.py (line 135)
```
+ 

```
[W] `u03` sympy/stats/crv_types.py (line 155)
```
+     def _cdf(self, x):

+         from sympy import asin

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < a),

  ... (4 more lines)
```
`u04` sympy/stats/crv_types.py (line 180)
```
-     >>> from sympy.stats import Arcsin, density

+     >>> from sympy.stats import Arcsin, density, cdf

```
`u05` sympy/stats/crv_types.py (line 192)
```
+     >>> cdf(X)(z)

+     Piecewise((0, a > z),

+             (2*asin(sqrt((-a + z)/(-a + b)))/pi, b >= z),

+             (1, True))

+ 

  ... (1 more lines)
```
`u06` sympy/stats/crv_types.py (line 605)
```
-                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x>=0),

+                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x >= 0),

```
`u07` sympy/stats/crv_types.py (line 672)
```
+     def _cdf(self, x):

+         p, a, b = self.p, self.a, self.b

+         return Piecewise(((S.One + (S(x)/b)**-a)**-p, x>=0),

+                     (S.Zero, True))

+ 

```
`u08` sympy/stats/crv_types.py (line 700)
```
-     >>> from sympy.stats import Dagum, density

+     >>> from sympy.stats import Dagum, density, cdf

```
`u09` sympy/stats/crv_types.py (line 713)
```
+     >>> cdf(X)(z)

+     Piecewise(((1 + (z/b)**(-a))**(-p), z >= 0), (0, True))

+ 

+ 

```
`u10` sympy/stats/crv_types.py (line 724)
```
+ 

```
`u11` sympy/stats/crv_types.py (line 788)
```
-     return rv(name, GammaDistribution, (k, 1/l))

+     return rv(name, GammaDistribution, (k, S.One/l))

```
>>> `u12` sympy/stats/crv_types.py (line 811)
```
-                 (S.One - exp(-self.rate*x), x>=0),

+                 (S.One - exp(-self.rate*x), x >= 0),

```
`u13` sympy/stats/crv_types.py (line 1044)
```
+     def _cdf(self, x):

+         a, s, m = self.a, self.s, self.m

+         return Piecewise((exp(-((x-m)/s)**(-a)), x >= m),

+                         (S.Zero, True))

+ 

```
`u14` sympy/stats/crv_types.py (line 1071)
```
-     >>> from sympy.stats import Frechet, density, E, std

+     >>> from sympy.stats import Frechet, density, E, std, cdf

```
`u15` sympy/stats/crv_types.py (line 1084)
```
+     >>> cdf(X)(z)

+      Piecewise((exp(-((-m + z)/s)**(-a)), m <= z), (0, True))

+ 

```
`u16` sympy/stats/crv_types.py (line 1113)
```
+     def _cdf(self, x):

+         k, theta = self.k, self.theta

+         return Piecewise(

+                     (lowergamma(k, S(x)/theta)/gamma(k), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u17` sympy/stats/crv_types.py (line 1188)
```
+ 

```
`u18` sympy/stats/crv_types.py (line 1202)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise((uppergamma(a,b/x)/gamma(a), x > 0),

+                         (S.Zero, True))

+ 

  ... (1 more lines)
```
`u19` sympy/stats/crv_types.py (line 1246)
```
+     >>> cdf(X)(z)

+     Piecewise((uppergamma(a, b/z)/gamma(a), z > 0), (0, True))

+ 

+ 

```
`u20` sympy/stats/crv_types.py (line 1257)
```
+ 

```
`u21` sympy/stats/crv_types.py (line 1325)
```
+ 

```
`u22` sympy/stats/crv_types.py (line 1373)
```
+ 

```
`u23` sympy/stats/crv_types.py (line 1387)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < S.Zero),

+             (1 - (1 - x**a)**b, x <= S.One),

  ... (3 more lines)
```
`u24` sympy/stats/crv_types.py (line 1412)
```
-     >>> from sympy.stats import Kumaraswamy, density, E, variance

+     >>> from sympy.stats import Kumaraswamy, density, E, variance, cdf

```
`u25` sympy/stats/crv_types.py (line 1427)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0),

+             (-(-z**a + 1)**b + 1, z <= 1),

+             (1, True))

```
`u26` sympy/stats/crv_types.py (line 1447)
```
+     def _cdf(self, x):

+         mu, b = self.mu, self.b

+         return Piecewise(

+                     (S.Half*exp((x - mu)/b), x < mu),

+                     (S.One - S.Half*exp(-(x - mu)/b), x >= mu)

  ... (2 more lines)
```
`u27` sympy/stats/crv_types.py (line 1471)
```
-     >>> from sympy.stats import Laplace, density

+     >>> from sympy.stats import Laplace, density, cdf

```
`u28` sympy/stats/crv_types.py (line 1483)
```
+     >>> cdf(X)(z)

+     Piecewise((exp((-mu + z)/b)/2, mu > z),

+             (-exp((mu - z)/b)/2 + 1, True))

+ 

```
`u29` sympy/stats/crv_types.py (line 1503)
```
+     def _cdf(self, x):

+         mu, s = self.mu, self.s

+         return S.One/(1 + exp(-(x - mu)/s))

+ 

```
`u30` sympy/stats/crv_types.py (line 1527)
```
-     >>> from sympy.stats import Logistic, density

+     >>> from sympy.stats import Logistic, density, cdf

```
`u31` sympy/stats/crv_types.py (line 1539)
```
+     >>> cdf(X)(z)

+     1/(exp((mu - z)/s) + 1)

+ 

```
`u32` sympy/stats/crv_types.py (line 1567)
```
-                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x>0),

+                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x > 0),

```
`u33` sympy/stats/crv_types.py (line 1713)
```
+     def _cdf(self, x):

+         mu, omega = self.mu, self.omega

+         return Piecewise(

+                     (lowergamma(mu, (mu/omega)*x**2)/gamma(mu), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u34` sympy/stats/crv_types.py (line 1740)
```
-     >>> from sympy.stats import Nakagami, density, E, variance

+     >>> from sympy.stats import Nakagami, density, E, variance, cdf

```
`u35` sympy/stats/crv_types.py (line 1769)
```
+     >>> cdf(X)(z)

+     Piecewise((lowergamma(mu, mu*z**2/omega)/gamma(mu), z > 0),

+             (0, True))

+ 

+ 

```
`u36` sympy/stats/crv_types.py (line 1948)
```
+ 

```
`u37` sympy/stats/crv_types.py (line 2039)
```
+ 

```
`u38` sympy/stats/crv_types.py (line 2229)
```
+     def _cdf(self, x):

+         nu = self.nu

+         return S.Half + x*gamma((nu+1)/2)*hyper((S.Half, (nu+1)/2),

+                                 (S(3)/2,), -x**2/nu)/(sqrt(pi*nu)*gamma(nu/2))

+ 

```
`u39` sympy/stats/crv_types.py (line 2254)
```
-     >>> from sympy.stats import StudentT, density, E, variance

+     >>> from sympy.stats import StudentT, density, E, variance, cdf

```
`u40` sympy/stats/crv_types.py (line 2276)
```
+     >>> cdf(X)(z)

+     1/2 + z*gamma(nu/2 + 1/2)*hyper((1/2, nu/2 + 1/2), (3/2,),

+                                 -z**2/nu)/(sqrt(pi)*sqrt(nu)*gamma(nu/2))

+ 

+ 

```
`u41` sympy/stats/crv_types.py (line 2288)
```
+ 

```
`u42` sympy/stats/crv_types.py (line 2299)
```
+ 

```
`u43` sympy/stats/crv_types.py (line 2556)
```
+     def _cdf(self, x):

+         n = self.n

+         k = Dummy("k")

+         return Piecewise((S.Zero, x < 0),

+                         (1/factorial(n)*Sum((-1)**k*binomial(n, k)*(x - k)**(n),

  ... (2 more lines)
```
`u44` sympy/stats/crv_types.py (line 2584)
```
-     >>> from sympy.stats import UniformSum, density

+     >>> from sympy.stats import UniformSum, density, cdf

```
`u45` sympy/stats/crv_types.py (line 2605)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0), (Sum((-1)**_k*(-_k + z)**n*binomial(n, _k),

+                     (_k, 0, floor(z)))/factorial(n), n >= z), (1, True))

+ 

+ 

  ... (7 more lines)
```

## Item 19  (django__django-12663)

**Issue:** Using SimpleLazyObject with a nested subquery annotation fails. Description (last modified by Jordan Ephron) Prior to 35431298226165986ad07e91f9d3aca721ff38ec it was possible to use a SimpleLazyObject in a queryset as demonstrated below. This new behavior appears to be a regression. Models from django.contrib.auth.models import User from django.db import models class A(models.Model): pass class B(models.Model): a = models.ForeignKey(A, on_delete=models.CASCADE) class C(models.Model): owner = models.ForeignKey(User, on_delete=models.CASCADE) TestCase from django.contrib.auth.models import User from django.db.models import OuterRef, Subquery from django.test import TestCase from django.utils.functional import SimpleLazyObject from ..models import A, B, C class BugTestCase(TestCase): def test_bug(self): owner_user = ( B.objects.filter(a=OuterRef("pk")) .annotate(owner_user=Subquery(C.object

>>> `u01` django/db/models/fields/__init__.py (line 23)
```
- from django.utils.functional import Promise, cached_property

+ from django.utils.functional import LazyObject, Promise, cached_property, empty

```
`u02` django/db/models/fields/__init__.py (line 806)
```
+         elif isinstance(value, LazyObject):

+             if value._wrapped is empty:

+                 value._setup()

+             value = value._wrapped

```
[W] `u03` django/db/models/fields/__init__.py (line 1770)
```
+         # Handle model instances - use their primary key

+         if hasattr(value, 'pk'):

+             value = value.pk

```

## Item 20  (django__django-14999)

**Issue:** RenameModel with db_table should be a noop. Description A RenameModel operation that already has db_table defined must be a noop. In Postgres, it drops and recreates foreign key constraints. In sqlite it recreates the table (as expected for a table renaming).

[W] `u01` django/db/migrations/operations/models.py (line 322)
```
+             old_db_table = old_model._meta.db_table

+             new_db_table = new_model._meta.db_table

+             # Don't alter when a table name is not changed.

+             if old_db_table == new_db_table:

+                 return

```
>>> `u02` django/db/migrations/operations/models.py (line 323)
```
-             schema_editor.alter_db_table(

-                 new_model,

-                 old_model._meta.db_table,

-                 new_model._meta.db_table,

-             )

+             schema_editor.alter_db_table(new_model, old_db_table, new_db_table)

```

## Item 21  (sympy__sympy-16792)

**Issue:** autowrap with cython backend fails when array arguments do not appear in wrapped expr When using the cython backend for autowrap, it appears that the code is not correctly generated when the function in question has array arguments that do not appear in the final expression. A minimal counterexample is: ```python from sympy.utilities.autowrap import autowrap from sympy import MatrixSymbol import numpy as np x = MatrixSymbol('x', 2, 1) expr = 1.0 f = autowrap(expr, args=(x,), backend='cython') f(np.array([[1.0, 2.0]])) ``` This should of course return `1.0` but instead fails with: ```python TypeError: only size-1 arrays can be converted to Python scalars ``` A little inspection reveals that this is because the corresponding C function is generated with an incorrect signature: ```C double autofunc(double x) { double autofunc_result; autofunc_result = 1.0; return autofunc_result; } ``` (`x`

[W] `u01` sympy/utilities/codegen.py (line 720)
```
+             # Map symbols to dimensions for MatrixSymbol/IndexedBase

+             extra_dimensions = {}

+             for arg in argument_sequence:

+                 if isinstance(arg, MatrixSymbol):

+                     extra_dimensions[arg] = [(S.Zero, dim - 1) for dim in arg.shape]

  ... (2 more lines)
```
[W] `u02` sympy/utilities/codegen.py (line 741)
```
-                     new_args.append(InputArgument(symbol))

+                     if symbol in extra_dimensions:

+                         new_args.append(InputArgument(symbol, dimensions=extra_dimensions[symbol]))

+                     else:

+                         new_args.append(InputArgument(symbol))

```
[W] `u03` sympy/utilities/codegen.py (line 1383)
```
+             # Map symbols to dimensions for MatrixSymbol/IndexedBase

+             extra_dimensions = {}

+             for arg in argument_sequence:

+                 if isinstance(arg, MatrixSymbol):

+                     extra_dimensions[arg] = [(S.Zero, dim - 1) for dim in arg.shape]

  ... (2 more lines)
```
`u04` sympy/utilities/codegen.py (line 1404)
```
-                     new_args.append(InputArgument(symbol))

+                     if symbol in extra_dimensions:

+                         new_args.append(InputArgument(symbol, dimensions=extra_dimensions[symbol]))

+                     else:

+                         new_args.append(InputArgument(symbol))

```
[W] `u05` sympy/utilities/codegen.py (line 1591)
```
+             # Map symbols to dimensions for MatrixSymbol/IndexedBase

+             extra_dimensions = {}

+             for arg in argument_sequence:

+                 if isinstance(arg, MatrixSymbol):

+                     extra_dimensions[arg] = [(S.Zero, dim - 1) for dim in arg.shape]

  ... (2 more lines)
```
`u06` sympy/utilities/codegen.py (line 1612)
```
-                     new_args.append(InputArgument(symbol))

+                     if symbol in extra_dimensions:

+                         new_args.append(InputArgument(symbol, dimensions=extra_dimensions[symbol]))

+                     else:

+                         new_args.append(InputArgument(symbol))

```
[W] `u07` sympy/utilities/codegen.py (line 1822)
```
+             # Map symbols to dimensions for MatrixSymbol/IndexedBase

+             extra_dimensions = {}

+             for arg in argument_sequence:

+                 if isinstance(arg, MatrixSymbol):

+                     extra_dimensions[arg] = [(S.Zero, dim - 1) for dim in arg.shape]

  ... (2 more lines)
```
`u08` sympy/utilities/codegen.py (line 1843)
```
-                     new_args.append(InputArgument(symbol))

+                     if symbol in extra_dimensions:

+                         new_args.append(InputArgument(symbol, dimensions=extra_dimensions[symbol]))

+                     else:

+                         new_args.append(InputArgument(symbol))

```
>>> `u09` sympy/utilities/codegen.py (line 2231)
```
-     return code_gen.routine(name, expr, argument_sequence, global_vars)

+     return code_gen.routine(name, expr, argument_sequence, global_vars)

```

## Item 22  (django__django-15741)

**Issue:** django.utils.formats.get_format should allow lazy parameter Description Commit [659d2421c7adb] (fixing #20296) triggered a regression when the date template filter (possibly others are affected too) receives a lazy string, like in some_date|date:_('Y-m-d'). This fails with: TypeError: getattr(): attribute name must be string in django.utils.formats.get_format.

[W] `u01` django/utils/formats.py (line 10)
```
+ from django.utils.encoding import force_str

```
[W] `u02` django/utils/formats.py (line 108)
```
+     format_type = force_str(format_type)

```
>>> `u03` django/utils/formats.py (line 235)
```
+         format = force_str(format)

```
`u04` django/utils/formats.py (line 239)
```
+         format = force_str(format)

```
`u05` django/utils/formats.py (line 243)
```
+         format = force_str(format)

```

## Item 23  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

>>> `u02` sympy/core/basic.py (line 2)
```
- from collections import Mapping, defaultdict

+ from collections.abc import Mapping

+ from collections import defaultdict

```
[W] `u08` sympy/stats/crv_types.py (line 47)
```
- from sympy import (log, sqrt, pi, S, Dummy, Interval, sympify, gamma,

-                    Piecewise, And, Eq, binomial, factorial, Sum, floor, Abs,

+ from sympy import (log, sqrt, pi, S, Dummy, Interval, sympify, gamma, asin,

+                    Piecewise, And, Eq, binomial, factorial, Sum, floor, Abs, uppergamma,

```
[W] `u10` sympy/stats/crv_types.py (line 155)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise((S.Zero, x < a),

+                          (2*asin(sqrt((x - a)/(b - a)))/pi, x <= b),

+                          (S.One, True))

  ... (1 more lines)
```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u03 sympy/core/containers.py; u04 sympy/core/function.py; u05 sympy/matrices/matrices.py; u06 sympy/matrices/sparse.py; u07 sympy/plotting/plot.py; u09 sympy/stats/crv_types.py; u11 sympy/stats/crv_types.py; u12 sympy/stats/crv_types.py; u13 sympy/stats/crv_types.py; u14 sympy/stats/crv_types.py; u15 sympy/stats/crv_types.py; u16 sympy/stats/crv_types.py; u17 sympy/stats/crv_types.py; u18 sympy/stats/crv_types.py; u19 sympy/stats/crv_types.py; u20 sympy/stats/crv_types.py; u21 sympy/stats/crv_types.py; u22 sympy/vector/coordsysrect.py)

## Item 24  (sympy__sympy-15017)

**Issue:** `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).size 1 ``` This was tested in sympy 1.2-rc1 running in Python 3.6.6 `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).si

`u01` sympy/tensor/array/dense_ndim_array.py (line 71)
```
-         list_length = functools.reduce(lambda x, y: x*y, shape)

+         list_length = functools.reduce(lambda x, y: x*y, shape, 1)

```
[W] `u02` sympy/tensor/array/dense_ndim_array.py (line 151)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u03` sympy/tensor/array/dense_ndim_array.py (line 176)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
>>> `u04` sympy/tensor/array/ndim_array.py (line 318)
```
+         if self.rank() == 0:

+             return self[()]

```
`u05` sympy/tensor/array/sparse_ndim_array.py (line 132)
```
-         loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u06` sympy/tensor/array/sparse_ndim_array.py (line 169)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```

## Item 25  (django__django-15731)

**Issue:** inspect.signature() returns incorrect signature on manager methods. Description (last modified by Shiva Kumar) inspect.signature returns incorrect signature information when used on queryset methods import inspect from django.db import models class Person(models.Model): name = models.CharField(max_length=100) print(inspect.signature(Person.objects.bulk_create)) # actual: (*args, **kwargs) # expected: (objs, batch_size=None, ignore_conflicts=False) ipython and jupyter seem to internally use inspect.signature to show documentation when using the <obj>? command and they too show incorrect signature information: The issue is due to the code at ​https://github.com/django/django/blob/fe2e1478464846638082219c933a4302e5cf3037/django/db/models/manager.py#L84 Although we are ensuring the decorated method has the right name and docstring on lines 87 and 88, complete metadata is not copied. The fix 

[W] `u01` django/db/models/manager.py (line 2)
```
+ from functools import wraps

```
[W] `u02` django/db/models/manager.py (line 83)
```
+             @wraps(method)

```
>>> `u03` django/db/models/manager.py (line 86)
```
-             manager_method.__name__ = method.__name__

-             manager_method.__doc__ = method.__doc__

```

## Item 26  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u06` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u07` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u12` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u18` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         return not self == other

```
>>> `u35` sympy/polys/polyclasses.py (line 1002)
```
-         return not f.__eq__(g)

+         return not f == g

```
`u36` sympy/polys/polyclasses.py (line 1006)
```
-             return f.__eq__(g)

+             return f == g

```
`u37` sympy/polys/polyclasses.py (line 1020)
```
-         return F.__lt__(G)

+         return F < G

```
`u38` sympy/polys/polyclasses.py (line 1024)
```
-         return F.__le__(G)

+         return F <= G

```
`u39` sympy/polys/polyclasses.py (line 1028)
```
-         return F.__gt__(G)

+         return F > G

```
`u40` sympy/polys/polyclasses.py (line 1032)
```
-         return F.__ge__(G)

+         return F >= G

```
`u41` sympy/polys/polyclasses.py (line 1467)
```
-         return F.__lt__(G)

+         return F < G

```
`u42` sympy/polys/polyclasses.py (line 1471)
```
-         return F.__le__(G)

+         return F <= G

```
`u43` sympy/polys/polyclasses.py (line 1475)
```
-         return F.__gt__(G)

+         return F > G

```
`u44` sympy/polys/polyclasses.py (line 1479)
```
-         return F.__ge__(G)

+         return F >= G

```
`u45` sympy/polys/polyclasses.py (line 1732)
```
-         return F.__lt__(G)

+         return F < G

```
`u46` sympy/polys/polyclasses.py (line 1736)
```
-         return F.__le__(G)

+         return F <= G

```
`u47` sympy/polys/polyclasses.py (line 1740)
```
-         return F.__gt__(G)

+         return F > G

```
`u48` sympy/polys/polyclasses.py (line 1744)
```
-         return F.__ge__(G)

+         return F >= G

```
(other omitted units, not shown: u03 sympy/core/basic.py; u04 sympy/core/exprtools.py; u05 sympy/core/exprtools.py; u08 sympy/core/numbers.py; u09 sympy/core/numbers.py; u10 sympy/core/numbers.py; u11 sympy/core/numbers.py; u14 sympy/core/numbers.py; u15 sympy/core/numbers.py; u16 sympy/core/numbers.py; u17 sympy/core/numbers.py; u19 sympy/core/numbers.py; u20 sympy/core/numbers.py; u21 sympy/geometry/entity.py; u22 sympy/physics/optics/medium.py; u23 sympy/physics/optics/medium.py; u24 sympy/physics/vector/dyadic.py; u25 sympy/physics/vector/frame.py; u26 sympy/physics/vector/vector.py; u27 sympy/polys/agca/modules.py; u28 s)

## Item 27  (django__django-11276)

**Issue:** Use Python stdlib html.escape() to in django.utils.html.escape() Description The function django.utils.html.escape() partially duplicates the Python stdlib function html.escape(). We can replace this duplication with wider community developed version. html.escape() has been available since Python 3.2: ​https://docs.python.org/3/library/html.html#html.escape This function is also faster than Django's. As Python bug ​https://bugs.python.org/issue18020 concludes, using .replace() can be faster than .translate(). This function gets called numerous times when rendering templates. After making the change locally, I saw the following improvement: master: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 50000 loops, best of 5: 4.03 usec per loop branch: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 100000 loops, best of 5: 2.45 u

[W] `u01` django/utils/html.py (line 4)
```
+ from html import escape as _html_escape

```
>>> `u02` django/utils/html.py (line 26)
```
- _html_escapes = {

-     ord('&'): '&amp;',

-     ord('<'): '&lt;',

-     ord('>'): '&gt;',

-     ord('"'): '&quot;',

-     ord("'"): '&#39;',

- }

- 

```
[W] `u03` django/utils/html.py (line 45)
```
-     return mark_safe(str(text).translate(_html_escapes))

+     return mark_safe(_html_escape(str(text), quote=True))

```

## Item 28  (sympy__sympy-23262)

**Issue:** Python code printer not respecting tuple with one element Hi, Thanks for the recent updates in SymPy! I'm trying to update my code to use SymPy 1.10 but ran into an issue with the Python code printer. MWE: ```python import inspect from sympy import lambdify inspect.getsource(lambdify([], tuple([1]))) ``` SymPy 1.9 and under outputs: ``` 'def _lambdifygenerated():\n return (1,)\n' ``` But SymPy 1.10 gives ``` 'def _lambdifygenerated():\n return (1)\n' ``` Note the missing comma after `1` that causes an integer to be returned instead of a tuple. For tuples with two or more elements, the generated code is correct: ```python inspect.getsource(lambdify([], tuple([1, 2]))) ``` In SymPy 1.10 and under, outputs: ``` 'def _lambdifygenerated():\n return (1, 2)\n' ``` This result is expected. Not sure if this is a regression. As this breaks my program which assumes the return type to always be a tu

`u01` sympy/utilities/lambdify.py (line 958)
```
+             # list: [a, b, ...]

```
`u02` sympy/utilities/lambdify.py (line 959)
```
+             inner = ', '.join(_recursive_to_string(doprint, e) for e in arg)

+             return left + inner + right

```
[W] `u03` sympy/utilities/lambdify.py (line 960)
```
+             # tuple: (a, b, ...). For single-element tuples we must

+             # include the trailing comma to ensure Python interprets it

+             # as a tuple: (a,)

+             if len(arg) == 1:

+                 return "(" + _recursive_to_string(doprint, arg[0]) + ",)"

```
>>> `u04` sympy/utilities/lambdify.py (line 961)
```
+             inner = ', '.join(_recursive_to_string(doprint, e) for e in arg)

+             return left + inner + right

```
`u05` sympy/utilities/lambdify.py (line 963)
```
-         return left +', '.join(_recursive_to_string(doprint, e) for e in arg) + right

```

## Item 29  (sympy__sympy-12419)

**Issue:** Sum of the elements of an identity matrix is zero I think this is a bug. I created a matrix by M.T * M under an assumption that M is orthogonal. SymPy successfully recognized that the result is an identity matrix. I tested its identity-ness by element-wise, queries, and sum of the diagonal elements and received expected results. However, when I attempt to evaluate the total sum of the elements the result was 0 while 'n' is expected. ``` from sympy import * from sympy import Q as Query n = Symbol('n', integer=True, positive=True) i, j = symbols('i j', integer=True) M = MatrixSymbol('M', n, n) e = None with assuming(Query.orthogonal(M)): e = refine((M.T * M).doit()) # Correct: M.T * M is an identity matrix. print(e, e[0, 0], e[0, 1], e[1, 0], e[1, 1]) # Correct: The output is True True print(ask(Query.diagonal(e)), ask(Query.integer_elements(e))) # Correct: The sum of the diagonal elements

[W] `u03` sympy/matrices/expressions/matexpr.py (line 2)
```
+ from sympy.functions.special.tensor_functions import KroneckerDelta

```
[W] `u04` sympy/matrices/expressions/matexpr.py (line 480)
```
-         else:

-             return S.Zero

+         return KroneckerDelta(i, j)

```
>>> `u08` sympy/physics/mechanics/linearize.py (line 264)
```
-         elif isinstance(op_point, collections.Iterable):

+         elif isinstance(op_point, collections.abc.Iterable):

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u05 sympy/matrices/matrices.py; u06 sympy/matrices/sparse.py; u07 sympy/matrices/tests/test_matrices.py; u09 sympy/plotting/plot.py; u10 sympy/printing/conventions.py; u11 sympy/tensor/array/arrayop.py; u12 sympy/tensor/array/arrayop.py; u13 sympy/tensor/array/ndim_array.py; u14 sympy/tensor/array/ndim_array.py; u15 sympy/tensor/array/ndim_array.py; u16 sympy/tensor/array/ndim_array.py; u17 sympy/tensor/array/ndim_array.py; u18 sympy/tensor/array/ndim_array.py; u19 sympy/tensor/indexed.py)

## Item 30  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

>>> `u01` sympy/combinatorics/permutations.py (line 168)
```
+ 

```
`u02` sympy/combinatorics/permutations.py (line 212)
```
+ 

```
`u03` sympy/combinatorics/permutations.py (line 463)
```
+ 

```
[W] `u04` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u05` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u06` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

+             if isinstance(a, cls):  # g

```
[W] `u07` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
`u08` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u09` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
`u10` sympy/combinatorics/permutations.py (line 880)
```
- 

```
`u11` sympy/combinatorics/permutations.py (line 920)
```
-         size = len(aform)

-         obj = Basic.__new__(cls, aform)

-         obj._array_form = aform

-         obj._size = size

-         return obj

```
[W] `u12` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+         return cls._af_new(aform)

+ 

+     @classmethod

  ... (1 more lines)
```
[W] `u13` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u14` sympy/combinatorics/permutations.py (line 1161)
```
-         rv = Perm.unrank_lex(self.size, rank)

+         rv = self.unrank_lex(self.size, rank)

```
`u15` sympy/combinatorics/permutations.py (line 1221)
```
-     @staticmethod

-     def rmul_with_af(*args):

+     @classmethod

+     def rmul_with_af(cls, *args):

```
`u16` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

+         rv = cls._af_new(_af_rmuln(*a))

```
`u17` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         return self._af_new(_af_rmul(a, b))

```
`u18` sympy/combinatorics/permutations.py (line 1240)
```
-         """This is needed to coerse other to Permutation in rmul."""

-         return Perm(other)*self

+         """This is needed to coerce other to Permutation in rmul."""

+         cls = type(self)

+         return cls(other)*self

```
[W] `u19` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
`u20` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u22` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
[W] `u23` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u24` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u25` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return self._af_new(id_perm)

```
`u26` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return self.unrank_nonlex(self.size, r + 1)

```
[W] `u27` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u28` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u29` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u30` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u31` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
`u32` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls(perm)

```
[W] `u33` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u34` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u35` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u36` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u37` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
`u38` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 31  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

`u01` sympy/stats/crv_types.py (line 49)
```
-                    Lambda, Basic, lowergamma, erf, erfc, I)

+                    Lambda, Basic, lowergamma, uppergamma, erf, erfc, I)

```
[W] `u02` sympy/stats/crv_types.py (line 51)
```
- from sympy import cos, exp, besseli

+ from sympy import cos, sin, tan, atan, exp, besseli, hyper, asin

```
[W] `u03` sympy/stats/crv_types.py (line 155)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < a),

+             (2*asin(sqrt((x - a)/(b - a)))/pi, x <= b),

  ... (2 more lines)
```
>>> `u04` sympy/stats/crv_types.py (line 668)
```
+     set = Interval(0, oo)

+ 

```
`u05` sympy/stats/crv_types.py (line 672)
```
+     def _cdf(self, x):

+         p, a, b = self.p, self.a, self.b

+         return Piecewise(

+             ((S.One + (x/b)**(-a))**(-p), x >= 0),

+             (S.Zero, True))

  ... (1 more lines)
```
`u06` sympy/stats/crv_types.py (line 1044)
```
+     def _cdf(self, x):

+         a, s, m = self.a, self.s, self.m

+         return Piecewise(

+             (exp(-((x-m)/s)**(-a)), x >= m),

+             (S.Zero, True))

  ... (1 more lines)
```
`u07` sympy/stats/crv_types.py (line 1113)
```
+     def _cdf(self, x):

+         k, theta = self.k, self.theta

+         return Piecewise(

+             (lowergamma(k, x/theta)/gamma(k), x > 0),

+             (S.Zero, True))

  ... (1 more lines)
```
`u08` sympy/stats/crv_types.py (line 1202)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (uppergamma(a, b/x)/gamma(a), x > 0),

+             (S.Zero, True))

  ... (1 more lines)
```
`u09` sympy/stats/crv_types.py (line 1387)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < 0),

+             (S.One - (S.One - x**a)**b, x <= 1),

  ... (2 more lines)
```
`u10` sympy/stats/crv_types.py (line 1447)
```
+     def _cdf(self, x):

+         mu, b = self.mu, self.b

+         return Piecewise(

+             (S.Half*exp((x - mu)/b), x < mu),

+             (S.One - S.Half*exp(-(x - mu)/b), x >= mu))

  ... (1 more lines)
```
`u11` sympy/stats/crv_types.py (line 1503)
```
+     def _cdf(self, x):

+         mu, s = self.mu, self.s

+         return S.One/(S.One + exp(-(x - mu)/s))

+ 

```
`u12` sympy/stats/crv_types.py (line 1713)
```
+     def _cdf(self, x):

+         mu, omega = self.mu, self.omega

+         return Piecewise(

+             (lowergamma(mu, mu/omega*x**2)/gamma(mu), x > 0),

+             (S.Zero, True))

  ... (1 more lines)
```
`u13` sympy/stats/crv_types.py (line 2229)
```
+     def _cdf(self, x):

+         nu = self.nu

+         return S.Half + x*gamma((nu+1)/2)*hyper((S.Half, (nu+1)/2),

+                                                  (S(3)/2,),

+                                                  -x**2/nu)/(sqrt(pi*nu)*gamma(nu/2))

  ... (1 more lines)
```
`u14` sympy/stats/crv_types.py (line 2556)
```
+     def _cdf(self, x):

+         n = self.n

+         k = Dummy("k")

+         return 1/factorial(n)*Sum((-1)**k*binomial(n, k)*(x - k)**(n), (k, 0, floor(x)))

+ 

```

## Item 32  (sympy__sympy-17318)

**Issue:** sqrtdenest raises IndexError ``` >>> sqrtdenest((3 - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2) Traceback (most recent call last): File "<stdin>", line 1, in <module> File "sympy\simplify\sqrtdenest.py", line 132, in sqrtdenest z = _sqrtdenest0(expr) File "sympy\simplify\sqrtdenest.py", line 242, in _sqrtdenest0 return expr.func(*[_sqrtdenest0(a) for a in args]) File "sympy\simplify\sqrtdenest.py", line 242, in _sqrtdenest0 return expr.func(*[_sqrtdenest0(a) for a in args]) File "sympy\simplify\sqrtdenest.py", line 235, in _sqrtdenest0 return _sqrtdenest1(expr) File "sympy\simplify\sqrtdenest.py", line 319, in _sqrtdenest1 val = _sqrt_match(a) File "sympy\simplify\sqrtdenest.py", line 159, in _sqrt_match r, b, a = split_surds(p) File "sympy\simplify\radsimp.py", line 1032, in split_surds g, b1, b2 = _split_gcd(*surds) File "sympy\simplify\radsimp.py", line 1068, in _split_gcd g = a[0] IndexError: t

`u01` sympy/simplify/radsimp.py (line 922)
```
-     num and den are sum of terms whose squares are rationals

+     num and den are sum of terms whose squares are positive rationals.

```
>>> `u02` sympy/simplify/radsimp.py (line 1063)
```
-     split an expression with terms whose squares are rationals

+     Split an expression with terms whose squares are positive rationals

```
`u03` sympy/simplify/radsimp.py (line 1065)
```
-     and a sum of terms with surds squared prime with g

+     and a sum of terms with surds squared prime with g.

```
[W] `u04` sympy/simplify/sqrtdenest.py (line 158)
```
-         if all((x**2).is_Rational for x in pargs):

+         sqargs = [x**2 for x in pargs]

+         if all(sq.is_Rational and sq.is_positive for sq in sqargs):

```

## Item 33  (django__django-12741)

**Issue:** Simplify signature of `DatabaseOperations.execute_sql_flush()` Description The current signature is: def execute_sql_flush(self, using, sql_list): The using argument can be dropped and inferred by the calling instance: self.connection.alias. def execute_sql_flush(self, sql_list): Some internal ises of this method are already doing: connection.ops.execute_sql_flush(connection.alias, sql_flush)

>>> `u01` django/core/management/commands/flush.py (line 62)
```
-                 connection.ops.execute_sql_flush(database, sql_list)

+                 connection.ops.execute_sql_flush(sql_list)

```
[W] `u02` django/db/backends/base/operations.py (line 402)
```
-     def execute_sql_flush(self, using, sql_list):

+     def execute_sql_flush(self, using, sql_list=None):

```
[W] `u03` django/db/backends/base/operations.py (line 404)
```
-         with transaction.atomic(using=using, savepoint=self.connection.features.can_rollback_ddl):

+         if sql_list is None:

+             sql_list = using

+         with transaction.atomic(using=self.connection.alias,

+                                 savepoint=self.connection.features.can_rollback_ddl):

```

## Item 34  (django__django-15987)

**Issue:** Fixture dirs duplicates undetected if dir is Path instance Description When FIXTURE_DIRS contains Path instances, the duplicate check in loaddata does not detect duplicates.

>>> `u01` django/core/management/commands/loaddata.py (line 364)
```
-         if len(fixture_dirs) != len(set(fixture_dirs)):

+         # Normalize path-like objects to strings for duplicate detection

+         normalized_fixture_dirs = [os.fspath(d) for d in fixture_dirs]

+         if len(normalized_fixture_dirs) != len(set(normalized_fixture_dirs)):

```
[W] `u02` django/core/management/commands/loaddata.py (line 369)
```
-             if app_dir in fixture_dirs:

+             # Check if app_dir matches any entry in FIXTURE_DIRS after normalization

+             if any(os.fspath(d) == app_dir for d in fixture_dirs):

```

## Item 35  (sympy__sympy-16597)

**Issue:** a.is_even does not imply a.is_finite I'm not sure what the right answer is here: ```julia In [1]: m = Symbol('m', even=True) In [2]: m.is_finite In [3]: print(m.is_finite) None ``` I would expect that a number should be finite before it can be even.

`u05` sympy/assumptions/ask_generated.py (line 27)
```
+         Q.finite | ~Q.algebraic,

+         Q.finite | ~Q.irrational,

+         Q.finite | ~Q.rational,

+         Q.finite | ~Q.transcendental,

```
`u06` sympy/assumptions/ask_generated.py (line 72)
```
-         Q.algebraic | Q.transcendental | ~Q.complex,

```
`u07` sympy/assumptions/ask_generated.py (line 75)
```
-         Q.irrational | Q.rational | ~Q.real,

```
`u08` sympy/assumptions/ask_generated.py (line 84)
```
-         Q.composite | Q.prime | ~Q.integer | ~Q.positive

+         Q.algebraic | Q.transcendental | ~Q.complex | ~Q.finite,

+         Q.composite | Q.prime | ~Q.integer | ~Q.positive,

+         Q.irrational | Q.rational | ~Q.finite | ~Q.real

```
`u09` sympy/assumptions/ask_generated.py (line 91)
```
-         Q.algebraic: set([Q.algebraic, Q.complex]),

+         Q.algebraic: set([Q.algebraic, Q.complex, Q.finite]),

```
`u10` sympy/assumptions/ask_generated.py (line 100)
```
-         Q.hermitian, Q.integer, Q.rational, Q.real]),

+         Q.finite, Q.hermitian, Q.integer, Q.rational, Q.real]),

```
`u11` sympy/assumptions/ask_generated.py (line 107)
```
-         Q.integer: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.rational, Q.real]),

+         Q.integer: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.integer, Q.rational, Q.real]),

```
>>> `u12` sympy/assumptions/ask_generated.py (line 112)
```
-         Q.irrational: set([Q.complex, Q.extended_real, Q.hermitian,

+         Q.irrational: set([Q.complex, Q.extended_real, Q.finite, Q.hermitian,

```
`u13` sympy/assumptions/ask_generated.py (line 125)
```
-         Q.odd: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.nonzero, Q.odd, Q.rational, Q.real]),

+         Q.odd: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.integer, Q.nonzero, Q.odd, Q.rational, Q.real]),

```
`u14` sympy/assumptions/ask_generated.py (line 133)
```
-         Q.prime: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.nonnegative, Q.nonzero, Q.positive, Q.prime,

-         Q.rational, Q.real]),

-         Q.rational: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.rational, Q.real]),

  ... (5 more lines)
```
`u15` sympy/assumptions/ask_generated.py (line 143)
```
-         Q.transcendental: set([Q.complex, Q.transcendental]),

+         Q.transcendental: set([Q.complex, Q.finite, Q.transcendental]),

```
`u16` sympy/assumptions/ask_generated.py (line 150)
```
-         Q.hermitian, Q.integer, Q.nonnegative, Q.nonpositive,

-         Q.rational, Q.real, Q.zero]),

+         Q.finite, Q.hermitian, Q.integer, Q.nonnegative,

+         Q.nonpositive, Q.rational, Q.real, Q.zero]),

```
[W] `u18` sympy/core/assumptions.py (line 167)
```
-     'algebraic      ->  complex',

+     'algebraic      ->  complex & finite',

```
[W] `u19` sympy/core/assumptions.py (line 178)
```
-     'transcendental ==  complex & !algebraic',

+     'transcendental ==  complex & !algebraic & finite',

```
[W] `u20` sympy/core/assumptions.py (line 193)
```
-     'irrational     ==  real & !rational',

+     'irrational     ==  real & !rational & finite',

```
(other omitted units, not shown: u01 sympy/assumptions/ask.py; u02 sympy/assumptions/ask.py; u03 sympy/assumptions/ask.py; u04 sympy/assumptions/ask.py; u17 sympy/core/assumptions.py; u21 sympy/core/power.py; u22 sympy/core/power.py; u23 sympy/printing/tree.py; u24 sympy/printing/tree.py; u25 sympy/printing/tree.py; u26 sympy/printing/tree.py; u27 sympy/tensor/indexed.py)

## Item 36  (sympy__sympy-20154)

**Issue:** partitions() reusing the output dictionaries The partitions() iterator in sympy.utilities.iterables reuses the output dictionaries. There is a caveat about it in the docstring. I'm wondering if it's really that important for it to do this. It shouldn't be that much of a performance loss to copy the dictionary before yielding it. This behavior is very confusing. It means that something as simple as list(partitions()) will give an apparently wrong result. And it can lead to much more subtle bugs if the partitions are used in a nontrivial way.

>>> `u01` sympy/utilities/iterables.py (line 1724)
```
-     {1: 2, 2: 2}

-     {1: 4, 2: 1}

+     {2: 2, 1: 2}

+     {2: 1, 1: 4}

```
`u02` sympy/utilities/iterables.py (line 1736)
```
-     {1: 1, 5: 1}

-     {2: 1, 4: 1}

+     {5: 1, 1: 1}

+     {4: 1, 2: 1}

```
`u03` sympy/utilities/iterables.py (line 1740)
```
-     Note that the _same_ dictionary object is returned each time.

-     This is for speed:  generating each partition goes quickly,

-     taking constant time, independent of n.

- 

```
`u04` sympy/utilities/iterables.py (line 1745)
```
-     [{1: 6}, {1: 6}, {1: 6}, {1: 6}]

- 

-     If you want to build a list of the returned dictionaries then

-     make a copy of them:

+     [{2: 3}, {2: 2, 1: 2}, {2: 1, 1: 4}, {1: 6}]

```
`u05` sympy/utilities/iterables.py (line 1750)
```
-     >>> [p.copy() for p in partitions(6, k=2)]  # doctest: +SKIP

-     [{2: 3}, {1: 2, 2: 2}, {1: 4, 2: 1}, {1: 6}]

-     >>> [(M, p.copy()) for M, p in partitions(6, k=2, size=True)]  # doctest: +SKIP

-     [(3, {2: 3}), (4, {1: 2, 2: 2}), (5, {1: 4, 2: 1}), (6, {1: 6})]

+     >>> [(M, p) for M, p in partitions(6, k=2, size=True)]

  ... (1 more lines)
```
`u06` sympy/utilities/iterables.py (line 1804)
```
-         yield sum(ms.values()), ms

+         yield sum(ms.values()), ms.copy()

```
[W] `u07` sympy/utilities/iterables.py (line 1806)
```
-         yield ms

+         yield ms.copy()

```
`u08` sympy/utilities/iterables.py (line 1844)
```
-             yield sum(ms.values()), ms

+             yield sum(ms.values()), ms.copy()

```
[W] `u09` sympy/utilities/iterables.py (line 1846)
```
-             yield ms

+             yield ms.copy()

```

## Item 37  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented    # sympy != other

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u07` sympy/core/numbers.py (line 699)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u08` sympy/core/numbers.py (line 707)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
>>> `u09` sympy/core/numbers.py (line 715)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u10` sympy/core/numbers.py (line 722)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
[W] `u11` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
[W] `u12` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u13` sympy/core/numbers.py (line 1284)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u14` sympy/core/numbers.py (line 1298)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u15` sympy/core/numbers.py (line 1312)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u16` sympy/core/numbers.py (line 1326)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u17` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
[W] `u18` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u19` sympy/core/numbers.py (line 1742)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u20` sympy/core/numbers.py (line 1760)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u21` sympy/core/numbers.py (line 1778)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u22` sympy/core/numbers.py (line 1796)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u23` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u24` sympy/core/numbers.py (line 2120)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u25` sympy/core/numbers.py (line 2129)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u26` sympy/core/numbers.py (line 2138)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u27` sympy/core/numbers.py (line 2147)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u28` sympy/core/numbers.py (line 2833)
```
-         return other is S.Infinity

+         return (other is S.Infinity) if isinstance(other, Expr) else NotImplemented

```
`u29` sympy/core/numbers.py (line 2836)
```
-         return other is not S.Infinity

+         return (other is not S.Infinity) if isinstance(other, Expr) else NotImplemented

```
`u30` sympy/core/numbers.py (line 2842)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u31` sympy/core/numbers.py (line 2851)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u32` sympy/core/numbers.py (line 2865)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u33` sympy/core/numbers.py (line 2879)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u34` sympy/core/numbers.py (line 3054)
```
-         return other is S.NegativeInfinity

+         return (other is S.NegativeInfinity) if isinstance(other, Expr) else NotImplemented

```
`u35` sympy/core/numbers.py (line 3057)
```
-         return other is not S.NegativeInfinity

+         return (other is not S.NegativeInfinity) if isinstance(other, Expr) else NotImplemented

```
`u36` sympy/core/numbers.py (line 3063)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u37` sympy/core/numbers.py (line 3077)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u38` sympy/core/numbers.py (line 3086)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u39` sympy/core/numbers.py (line 3095)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u40` sympy/core/numbers.py (line 3220)
```
-         return other is S.NaN

+         return (other is S.NaN) if isinstance(other, Expr) else NotImplemented

```
`u41` sympy/core/numbers.py (line 3223)
```
-         return other is not S.NaN

+         return (other is not S.NaN) if isinstance(other, Expr) else NotImplemented

```
`u42` sympy/core/numbers.py (line 3341)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
`u43` sympy/core/numbers.py (line 3350)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u44` sympy/core/numbers.py (line 3356)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u45` sympy/core/numbers.py (line 3377)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u46` sympy/core/numbers.py (line 3390)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u47` sympy/core/numbers.py (line 3401)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
(other omitted units, not shown: u03 sympy/core/expr.py; u04 sympy/core/expr.py; u05 sympy/core/expr.py; u06 sympy/core/expr.py)

## Item 38  (sympy__sympy-20154)

**Issue:** partitions() reusing the output dictionaries The partitions() iterator in sympy.utilities.iterables reuses the output dictionaries. There is a caveat about it in the docstring. I'm wondering if it's really that important for it to do this. It shouldn't be that much of a performance loss to copy the dictionary before yielding it. This behavior is very confusing. It means that something as simple as list(partitions()) will give an apparently wrong result. And it can lead to much more subtle bugs if the partitions are used in a nontrivial way.

`u01` sympy/utilities/iterables.py (line 1740)
```
-     Note that the _same_ dictionary object is returned each time.

-     This is for speed:  generating each partition goes quickly,

-     taking constant time, independent of n.

+     Each partition is a new dictionary.

```
`u02` sympy/utilities/iterables.py (line 1745)
```
-     [{1: 6}, {1: 6}, {1: 6}, {1: 6}]

- 

-     If you want to build a list of the returned dictionaries then

-     make a copy of them:

- 

  ... (1 more lines)
```
`u03` sympy/utilities/iterables.py (line 1752)
```
-     >>> [(M, p.copy()) for M, p in partitions(6, k=2, size=True)]  # doctest: +SKIP

+     >>> [(M, p) for M, p in partitions(6, k=2, size=True)]

```
`u04` sympy/utilities/iterables.py (line 1754)
```
- 

```
`u05` sympy/utilities/iterables.py (line 1804)
```
-         yield sum(ms.values()), ms

+         yield sum(ms.values()), ms.copy()

```
[W] `u06` sympy/utilities/iterables.py (line 1806)
```
-         yield ms

+         yield ms.copy()

```
`u07` sympy/utilities/iterables.py (line 1844)
```
-             yield sum(ms.values()), ms

+             yield sum(ms.values()), ms.copy()

```
[W] `u08` sympy/utilities/iterables.py (line 1846)
```
-             yield ms

+             yield ms.copy()

```
`u09` sympy/utilities/iterables.py (line 1858)
```
-         partitions are generated *in place* (see examples).

+         partitions are generated as new lists (see examples).

```
`u10` sympy/utilities/iterables.py (line 1890)
```
-     When ``m`` is given, a given list objects will be used more than

-     once for speed reasons so you will not see the correct partitions

-     unless you make a copy of each as it is generated:

+     Each partition is a new list.

```
`u11` sympy/utilities/iterables.py (line 1895)
```
-     [[1, 1, 1], [1, 1, 1], [1, 1, 1], [2, 2, 2]]

-     >>> [list(p) for p in ordered_partitions(7, 3)]

```
`u12` sympy/utilities/iterables.py (line 1899)
```
+ 

```
>>> `u13` sympy/utilities/iterables.py (line 1970)
```
-                     yield a

+                     yield a.copy()

```
`u14` sympy/utilities/iterables.py (line 1975)
```
-                     yield a

+                     yield a.copy()

```
`u15` sympy/utilities/iterables.py (line 1981)
```
-                         yield a

+                         yield a.copy()

```

## Item 39  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

`u01` sympy/combinatorics/permutations.py (line 168)
```
+ 

```
`u02` sympy/combinatorics/permutations.py (line 212)
```
+ 

```
`u03` sympy/combinatorics/permutations.py (line 463)
```
+ 

```
[W] `u04` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u05` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u06` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

+             if isinstance(a, cls):  # g

```
[W] `u07` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
`u08` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u09` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
`u10` sympy/combinatorics/permutations.py (line 880)
```
- 

```
>>> `u11` sympy/combinatorics/permutations.py (line 920)
```
-         size = len(aform)

-         obj = Basic.__new__(cls, aform)

-         obj._array_form = aform

-         obj._size = size

-         return obj

```
[W] `u12` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+         return cls._af_new(aform)

+ 

+     @classmethod

  ... (1 more lines)
```
[W] `u13` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u14` sympy/combinatorics/permutations.py (line 1161)
```
-         rv = Perm.unrank_lex(self.size, rank)

+         rv = self.unrank_lex(self.size, rank)

```
`u15` sympy/combinatorics/permutations.py (line 1221)
```
-     @staticmethod

-     def rmul_with_af(*args):

+     @classmethod

+     def rmul_with_af(cls, *args):

```
`u16` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

+         rv = cls._af_new(_af_rmuln(*a))

```
`u17` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         return self._af_new(_af_rmul(a, b))

```
`u18` sympy/combinatorics/permutations.py (line 1240)
```
-         """This is needed to coerse other to Permutation in rmul."""

-         return Perm(other)*self

+         """This is needed to coerce other to Permutation in rmul."""

+         cls = type(self)

+         return cls(other)*self

```
[W] `u19` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
`u20` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u22` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
[W] `u23` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u24` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u25` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return self._af_new(id_perm)

```
`u26` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return self.unrank_nonlex(self.size, r + 1)

```
[W] `u27` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u28` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u29` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u30` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u31` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
`u32` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls(perm)

```
[W] `u33` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u34` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u35` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u36` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u37` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
`u38` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 40  (django__django-14053)

**Issue:** HashedFilesMixin's post_process() yields multiple times for the same file Description As part of fixing #24452, the implementation of HashedFilesMixin (used by both ManifestStaticFilesStorage and CachedStaticFilesStorage) was changed such that it performs several passes against the found files, therefore ensuring that nested references between the files are correctly handled. Performing these several passes is both necessary and not a problem in itself, however at present post_process() returns (via yield) the same original filename multiple times back to collectstatic's collect(). For example using Django 1.11.5 with the contrib.admin app enabled: $ ./manage.py collectstatic --noinput | grep 'admin/css/base.css' Copying '/home/vagrant/python/lib/python2.7/site-packages/django/contrib/admin/static/admin/css/base.css' Post-processed 'admin/css/base.css' as 'admin/css/base.31652d31b392.css

`u01` django/contrib/staticfiles/storage.py (line 215)
```
+ 

+         For storages that perform multiple passes (to handle nested references),

+         only yield once per original file with its final, post-processed name.

```
`u02` django/contrib/staticfiles/storage.py (line 216)
```
-         # don't even dare to process the files if we're in dry run mode

+         # Don't even dare to process the files if we're in dry run mode.

```
`u03` django/contrib/staticfiles/storage.py (line 220)
```
-         # where to store the new paths

+         # Where to store the new paths.

```
`u04` django/contrib/staticfiles/storage.py (line 223)
```
-         # build a list of adjustable files

+         # Build a list of adjustable files.

```
[W] `u05` django/contrib/staticfiles/storage.py (line 228)
```
+         adjustable_paths_set = set(adjustable_paths)

+ 

+         # Results for adjustable files are deferred until the end so the caller

+         # only sees the final name after all post-processing passes.

+         adjustable_results = {}

  ... (1 more lines)
```
[W] `u06` django/contrib/staticfiles/storage.py (line 230)
```
-         for name, hashed_name, processed, _ in self._post_process(paths, adjustable_paths, hashed_files):

-             yield name, hashed_name, processed

+         for name, hashed_name, processed, _ in self._post_process(

+             paths, adjustable_paths_set, hashed_files

+         ):

  ... (7 more lines)
```
`u07` django/contrib/staticfiles/storage.py (line 235)
```
+         substitutions = False

```
>>> `u08` django/contrib/staticfiles/storage.py (line 237)
```
-             for name, hashed_name, processed, subst in self._post_process(paths, adjustable_paths, hashed_files):

-                 yield name, hashed_name, processed

+             for name, hashed_name, processed, subst in self._post_process(

+                 paths, adjustable_paths_set, hashed_files

+             ):

+                 if isinstance(processed, Exception):

+                     yield name, hashed_name, processed

+                     return

+                 adjustable_results[name] = (hashed_name, processed)

```
`u09` django/contrib/staticfiles/storage.py (line 246)
```
+             return

```
`u10` django/contrib/staticfiles/storage.py (line 247)
```
-         # Store the processed paths

+         # Store the processed paths.

```
`u11` django/contrib/staticfiles/storage.py (line 250)
```
+         # Yield results for adjustable files once, with their final names.

+         def path_level(name):

+             return len(name.split(os.sep))

+ 

+         for name in sorted(adjustable_results, key=path_level, reverse=True):

  ... (4 more lines)
```

## Item 41  (django__django-15161)

**Issue:** Use simplified paths for deconstruct of expressions Description Previously F() deconstructed to: django.db.models.expressions.F(). But since it can also be imported from django.db.models, ​PR #14047 changed it to deconstruct to django.db.models.F(). This simplifies generated migration code where it will be referenced only as from django.db import models / models.F(). As Mariusz pointed out on the PR, the same technique can be applied to other expressions, further simplifying generated migrations.

`u01` django/db/models/expressions.py (line 392)
```
- @deconstructible

+ @deconstructible(path='django.db.models.Expression')

```
>>> `u02` django/db/models/expressions.py (line 641)
```
+ @deconstructible(path='django.db.models.OuterRef')

```
[W] `u03` django/db/models/expressions.py (line 653)
```
+ @deconstructible(path='django.db.models.Func')

```
[W] `u04` django/db/models/expressions.py (line 733)
```
+ @deconstructible(path='django.db.models.Value')

```
`u05` django/db/models/expressions.py (line 914)
```
+ @deconstructible(path='django.db.models.ExpressionList')

```
[W] `u06` django/db/models/expressions.py (line 955)
```
+ @deconstructible(path='django.db.models.ExpressionWrapper')

```
[W] `u07` django/db/models/expressions.py (line 987)
```
+ @deconstructible(path='django.db.models.When')

```
[W] `u08` django/db/models/expressions.py (line 1054)
```
+ @deconstructible(path='django.db.models.Case')

```
[W] `u09` django/db/models/expressions.py (line 1227)
```
+ @deconstructible(path='django.db.models.OrderBy')

```
`u10` django/db/models/expressions.py (line 1309)
```
+ @deconstructible(path='django.db.models.Window')

```
`u11` django/db/models/expressions.py (line 1414)
```
+ @deconstructible(path='django.db.models.WindowFrame')

```
`u12` django/db/models/expressions.py (line 1473)
```
+ @deconstructible(path='django.db.models.RowRange')

```
`u13` django/db/models/expressions.py (line 1480)
```
+ @deconstructible(path='django.db.models.ValueRange')

```

## Item 42  (django__django-16819)

**Issue:** Reduce Add/RemoveIndex migration operations. Description We should reduce AddIndex/RemoveIndex operations when optimizing migration operations.

`u01` django/db/migrations/operations/models.py (line 305)
```
+         elif (

+             type(operation) is AddIndex

+             and self.name_lower == operation.model_name_lower

+             and not self.options.get("proxy", False)

+         ):

  ... (36 more lines)
```
>>> `u02` django/db/migrations/operations/models.py (line 809)
```
+     def references_model(self, name, app_label):

+         return name.lower() == self.model_name_lower

+ 

+     def can_reduce_through(self, operation, app_label):

+         return not operation.references_model(self.model_name, app_label)

+ 

+     def reduce(self, operation, app_label):

+         return super().reduce(operation, app_label) or self.can_reduce_through(

+             operation, app_label

+         )

+ 

```
[W] `u03` django/db/migrations/operations/models.py (line 863)
```
+     def references_field(self, model_name, name, app_label):

+         if model_name.lower() != self.model_name_lower:

+             return False

+         # If we can't reliably introspect field references (expressions/

+         # conditional indexes), be conservative.

  ... (49 more lines)
```
`u04` django/db/migrations/operations/models.py (line 906)
```
+     def reduce(self, operation, app_label):

+         if (

+             isinstance(operation, DeleteModel)

+             and self.model_name_lower == operation.name_lower

+         ):

  ... (3 more lines)
```

## Item 43  (sympy__sympy-14711)

**Issue:** vector add 0 error ```python from sympy.physics.vector import ReferenceFrame, Vector from sympy import symbols sum([N.x, (0 * N.x)]) ``` gives ``` --------------------------------------------------------------------------- TypeError Traceback (most recent call last) <ipython-input-1-0b9155eecc0e> in <module>() 2 from sympy import symbols 3 N = ReferenceFrame('N') ----> 4 sum([N.x, (0 * N.x)]) /usr/local/lib/python3.6/site-packages/sympy/physics/vector/vector.py in __add__(self, other) 59 """The add operator for Vector. """ 60 #if other == 0: return self ---> 61 other = _check_vector(other) 62 return Vector(self.args + other.args) 63 /usr/local/lib/python3.6/site-packages/sympy/physics/vector/vector.py in _check_vector(other) 708 def _check_vector(other): 709 if not isinstance(other, Vector): --> 710 raise TypeError('A Vector must be supplied') 711 return other TypeError: A Vector must be

>>> `u09` sympy/matrices/sparse.py (line 55)
```
-             if isinstance(args[2], collections.Callable):

+             if isinstance(args[2], collections.abc.Callable):

```
[W] `u12` sympy/physics/vector/vector.py (line 59)
```
+         if other == 0:

+             return self

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u03 sympy/core/containers.py; u04 sympy/core/expr.py; u05 sympy/core/function.py; u06 sympy/matrices/common.py; u07 sympy/matrices/common.py; u08 sympy/matrices/matrices.py; u10 sympy/physics/mechanics/linearize.py; u11 sympy/physics/units/util.py; u13 sympy/plotting/plot.py; u14 sympy/printing/conventions.py; u15 sympy/tensor/array/arrayop.py; u16 sympy/tensor/array/arrayop.py; u17 sympy/tensor/array/ndim_array.py; u18 sympy/tensor/array/ndim_array.py; u19 sympy/tensor/array/ndim_array.py; u20 sympy/tensor/array/ndim_array.py; u21)

## Item 44  (django__django-15161)

**Issue:** Use simplified paths for deconstruct of expressions Description Previously F() deconstructed to: django.db.models.expressions.F(). But since it can also be imported from django.db.models, ​PR #14047 changed it to deconstruct to django.db.models.F(). This simplifies generated migration code where it will be referenced only as from django.db import models / models.F(). As Mariusz pointed out on the PR, the same technique can be applied to other expressions, further simplifying generated migrations.

`u01` django/db/models/expressions.py (line 392)
```
- @deconstructible

+ @deconstructible(path='django.db.models.Expression')

```
`u02` django/db/models/expressions.py (line 639)
```
+ @deconstructible(path='django.db.models.OuterRef')

```
[W] `u03` django/db/models/expressions.py (line 651)
```
+ @deconstructible(path='django.db.models.Func')

```
[W] `u04` django/db/models/expressions.py (line 731)
```
+ @deconstructible(path='django.db.models.Value')

```
>>> `u05` django/db/models/expressions.py (line 912)
```
+ @deconstructible(path='django.db.models.ExpressionList')

```
[W] `u06` django/db/models/expressions.py (line 953)
```
+ @deconstructible(path='django.db.models.ExpressionWrapper')

```
[W] `u07` django/db/models/expressions.py (line 985)
```
+ @deconstructible(path='django.db.models.When')

```
[W] `u08` django/db/models/expressions.py (line 1052)
```
+ @deconstructible(path='django.db.models.Case')

```
`u09` django/db/models/expressions.py (line 1133)
```
+ @deconstructible(path='django.db.models.Subquery')

```
`u10` django/db/models/expressions.py (line 1190)
```
+ @deconstructible(path='django.db.models.Exists')

```
[W] `u11` django/db/models/expressions.py (line 1225)
```
+ @deconstructible(path='django.db.models.OrderBy')

```
`u12` django/db/models/expressions.py (line 1307)
```
+ @deconstructible(path='django.db.models.Window')

```
`u13` django/db/models/expressions.py (line 1412)
```
+ @deconstructible(path='django.db.models.WindowFrame')

```
`u14` django/db/models/expressions.py (line 1471)
```
+ @deconstructible(path='django.db.models.RowRange')

```
`u15` django/db/models/expressions.py (line 1478)
```
+ @deconstructible(path='django.db.models.ValueRange')

```

## Item 45  (django__django-12304)

**Issue:** Enumeration Types are not usable in templates. Description (last modified by Mariusz Felisiak) The new ​enumeration types are great but can't be used in Django templates due to their being callable. For example this doesn't work: {% if student.year_in_school == YearInSchool.FRESHMAN %} This is because YearInSchool, being a class, is callable, and Django Templates always call callables with no arguments. The call fails because the required value argument is missing. The easy solution would be to declare do_not_call_in_templates = True on the various Choices classes.

[W] `u01` django/db/models/enums.py (line 10)
```
-     def __new__(metacls, classname, bases, classdict):

+     do_not_call_in_templates = True

+ 

+ 

+     def __new__(metacls, classname, bases, classdict, **kwargs):

```
>>> `u02` django/db/models/enums.py (line 27)
```
-         cls = super().__new__(metacls, classname, bases, classdict)

+         cls = super().__new__(metacls, classname, bases, classdict, **kwargs)

```

## Item 46  (django__django-16560)

**Issue:** Allow to customize the code attribute of ValidationError raised by BaseConstraint.validate Description It is currently possible to customize the violation_error_message of a ValidationError raised by a constraint but not the code. I'd like to add a new violation_error_message parameter to BaseConstraint to allow to easily add one. Currently, to achieve the same result, you have to subclass the constraint to tweak validate to catch and reraise the ValidationError. Since the documentation recommends to Provide a descriptive error code to the constructor: when raising a ValidationError in ​https://docs.djangoproject.com/en/4.1/ref/forms/validation/#raising-validationerror , I think it would make sense to provide this possibility for errors raised by constraints. If you think it would be a good idea, I'd be happy to work on a PR.

`u01` django/contrib/postgres/constraints.py (line 34)
```
+         violation_error_code=None,

```
`u02` django/contrib/postgres/constraints.py (line 62)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(

+             name=name,

+             violation_error_code=violation_error_code,

+             violation_error_message=violation_error_message,

  ... (1 more lines)
```
>>> `u03` django/contrib/postgres/constraints.py (line 151)
```
+                 and self.violation_error_code == other.violation_error_code

```
`u04` django/contrib/postgres/constraints.py (line 156)
```
-         return "<%s: index_type=%s expressions=%s name=%s%s%s%s%s>" % (

+         return "<%s: index_type=%s expressions=%s name=%s%s%s%s%s%s>" % (

```
`u05` django/contrib/postgres/constraints.py (line 164)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 else " violation_error_code=%r" % self.violation_error_code

+             ),

```
`u06` django/contrib/postgres/constraints.py (line 206)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(

+                     self.get_violation_error_message(), code=self.violation_error_code

+                 )

```
`u07` django/contrib/postgres/constraints.py (line 211)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(

+                     self.get_violation_error_message(), code=self.violation_error_code

+                 )

```
[W] `u08` django/db/models/constraints.py (line 20)
```
+     violation_error_code = None

```
[W] `u09` django/db/models/constraints.py (line 23)
```
-     # def __init__(self, *, name, violation_error_message=None):

-     def __init__(self, *args, name=None, violation_error_message=None):

+     # def __init__(

+     #     self, *, name, violation_error_code=None, violation_error_message=None

+     # ):

  ... (3 more lines)
```
[W] `u10` django/db/models/constraints.py (line 32)
```
+         if violation_error_code is not None:

+             self.violation_error_code = violation_error_code

```
[W] `u11` django/db/models/constraints.py (line 76)
```
+         if self.violation_error_code is not None:

+             kwargs["violation_error_code"] = self.violation_error_code

```
[W] `u12` django/db/models/constraints.py (line 84)
```
-     def __init__(self, *, check, name, violation_error_message=None):

+     def __init__(

+         self, *, check, name, violation_error_code=None, violation_error_message=None

+     ):

```
[W] `u13` django/db/models/constraints.py (line 90)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(

+             name=name,

+             violation_error_code=violation_error_code,

+             violation_error_message=violation_error_message,

  ... (1 more lines)
```
[W] `u14` django/db/models/constraints.py (line 114)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(

+                     self.get_violation_error_message(), code=self.violation_error_code

+                 )

```
[W] `u15` django/db/models/constraints.py (line 119)
```
-         return "<%s: check=%s name=%s%s>" % (

+         return "<%s: check=%s name=%s%s%s>" % (

```
[W] `u16` django/db/models/constraints.py (line 123)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 else " violation_error_code=%r" % self.violation_error_code

+             ),

```
[W] `u17` django/db/models/constraints.py (line 136)
```
+                 and self.violation_error_code == other.violation_error_code

```
[W] `u18` django/db/models/constraints.py (line 165)
```
+         violation_error_code=None,

```
[W] `u19` django/db/models/constraints.py (line 215)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(

+             name=name,

+             violation_error_code=violation_error_code,

+             violation_error_message=violation_error_message,

  ... (1 more lines)
```
[W] `u20` django/db/models/constraints.py (line 295)
```
-         return "<%s:%s%s%s%s%s%s%s%s>" % (

+         return "<%s:%s%s%s%s%s%s%s%s%s>" % (

```
[W] `u21` django/db/models/constraints.py (line 304)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 else " violation_error_code=%r" % self.violation_error_code

+             ),

```
[W] `u22` django/db/models/constraints.py (line 322)
```
+                 and self.violation_error_code == other.violation_error_code

```
[W] `u23` django/db/models/constraints.py (line 387)
```
-                     raise ValidationError(self.get_violation_error_message())

+                     raise ValidationError(

+                         self.get_violation_error_message(),

+                         code=self.violation_error_code,

+                     )

```
[W] `u25` django/db/models/constraints.py (line 402)
```
-                     raise ValidationError(self.get_violation_error_message())

+                     raise ValidationError(

+                         self.get_violation_error_message(),

+                         code=self.violation_error_code,

+                     )

```
(other omitted units, not shown: u24 django/db/models/constraints.py)

## Item 47  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

`u01` sympy/combinatorics/permutations.py (line 168)
```
+ 

```
`u02` sympy/combinatorics/permutations.py (line 212)
```
+ 

```
`u03` sympy/combinatorics/permutations.py (line 463)
```
+ 

```
[W] `u04` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u05` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u06` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

+             if isinstance(a, cls):  # g

```
[W] `u07` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
`u08` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u09` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
`u10` sympy/combinatorics/permutations.py (line 880)
```
- 

```
`u11` sympy/combinatorics/permutations.py (line 920)
```
-         size = len(aform)

-         obj = Basic.__new__(cls, aform)

-         obj._array_form = aform

-         obj._size = size

-         return obj

```
[W] `u12` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+         return cls._af_new(aform)

+ 

+     @classmethod

  ... (1 more lines)
```
[W] `u13` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u14` sympy/combinatorics/permutations.py (line 1161)
```
-         rv = Perm.unrank_lex(self.size, rank)

+         rv = self.unrank_lex(self.size, rank)

```
`u15` sympy/combinatorics/permutations.py (line 1221)
```
-     @staticmethod

-     def rmul_with_af(*args):

+     @classmethod

+     def rmul_with_af(cls, *args):

```
`u16` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

+         rv = cls._af_new(_af_rmuln(*a))

```
`u17` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         return self._af_new(_af_rmul(a, b))

```
`u18` sympy/combinatorics/permutations.py (line 1240)
```
-         """This is needed to coerse other to Permutation in rmul."""

-         return Perm(other)*self

+         """This is needed to coerce other to Permutation in rmul."""

+         cls = type(self)

+         return cls(other)*self

```
[W] `u19` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
>>> `u20` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u22` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
[W] `u23` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u24` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u25` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return self._af_new(id_perm)

```
`u26` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return self.unrank_nonlex(self.size, r + 1)

```
[W] `u27` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u28` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u29` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u30` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u31` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
`u32` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls(perm)

```
[W] `u33` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u34` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u35` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u36` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u37` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
`u38` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 48  (django__django-13128)

**Issue:** make temporal subtraction work without ExpressionWrapper Description class Experiment(models.Model): start = models.DateTimeField() end = models.DateTimeField() Experiment.objects.annotate( delta=F('end') - F('start') + Value(datetime.timedelta(), output_field=DurationField()) ) This gives: django.core.exceptions.FieldError: Expression contains mixed types: DateTimeField, DurationField. You must set output_field.

[W] `u01` django/db/models/expressions.py (line 444)
```
+     def _resolve_output_field(self):

+         # Infer the output type of temporal subtraction.

+         #

+         # Backend-specific compilation of ``<temporal> - <temporal>`` happens

+         # via TemporalSubtraction in as_sql(). Without matching output field

  ... (20 more lines)
```
>>> `u02` django/db/models/expressions.py (line 460)
```
-         if self.connector == self.SUB and lhs_type in datetime_fields and lhs_type == rhs_type:

+         if (

+             self.connector == self.SUB and

+             lhs_type in datetime_fields and

+             lhs_type == rhs_type

+         ):

```

## Item 49  (django__django-14631)

**Issue:** BaseForm's _clean_fields() and changed_data should access values via BoundField Description (last modified by Chris Jerdonek) While working on #32917, I noticed that ​BaseForm._clean_fields() and ​BaseForm.changed_data don't currently access their values through a BoundField object. It would be better for consistency if they did, and to reduce the number of code paths. One consequence of the current code is that form._clean_fields() can return a different value from form[name].initial when they should be the same. This case is almost, but not quite, covered by ​test_datetime_clean_initial_callable_disabled() (the test can be adjusted to cover this case). As part of this ticket and in line with accessing data through the BoundField objects, I noticed that the code would also be simpler if the per-field logic of changed_data() were moved into a method of the BoundField class. It could be c

>>> `u01` django/forms/boundfield.py (line 3)
```
+ from django.core.exceptions import ValidationError

```
`u02` django/forms/boundfield.py (line 120)
```
-         return self.form._field_data_value(self.field, self.html_name)

+         return self.form._widget_data_value(self.field.widget, self.html_name)

```
`u03` django/forms/boundfield.py (line 132)
```
+     def _has_changed(self):

+         field = self.field

+         if field.show_hidden_initial:

+             hidden_widget = field.hidden_widget()

+             initial_value = self.form._widget_data_value(

  ... (11 more lines)
```
[W] `u04` django/forms/forms.py (line 145)
```
+     def _bound_items(self):

+         """Yield (name, bf) pairs, where bf is a BoundField object."""

+         for name in self.fields:

+             yield name, self[name]

+ 

```
[W] `u09` django/forms/forms.py (line 389)
```
-         for name, field in self.fields.items():

-             if field.disabled:

-                 value = self.get_initial_for_field(field, name)

-             else:

-                 value = self._field_data_value(field, self.add_prefix(name))

  ... (3 more lines)
```
(other omitted units, not shown: u05 django/forms/forms.py; u06 django/forms/forms.py; u07 django/forms/forms.py; u08 django/forms/forms.py; u10 django/forms/forms.py; u11 django/forms/forms.py)

## Item 50  (sympy__sympy-20916)

**Issue:** pprint unicode does not format subscripts on Greek letters Good: [ -t₀⋅w₀ -t₁⋅w₀ -t₂⋅w₀] Bad: [ -t₀⋅ω0 -t₁⋅ω0 -t₂⋅ω0]

[W] `u01` sympy/printing/conventions.py (line 9)
```
- _name_with_digits_p = re.compile(r'^([a-zA-Z]+)([0-9]+)$')

+ _name_with_digits_p = re.compile(r'^([^\W\d_]+)(\d+)$', re.U)

```
>>> `u02` sympy/printing/conventions.py (line 62)
```
-     # make a little exception when a name ends with digits, i.e. treat them

+     # Make a little exception when a name ends with digits, i.e. treat them

```

## Item 51  (sympy__sympy-15875)

**Issue:** is_zero is incorrect on complex integer `is_zero` should return `None` if it cannot decide, but should never give the wrong answer. However: ``` >>> e = -2*I + (1 + I)**2 >>> e.is_zero False >>> simplify(e).is_zero True ``` This is causing errors in determining the rank of a matrix. See issue #15872 Fixing is_zero for complex numbers while Add References to other Issues or PRs #15873 Other comments: <!-- BEGIN RELEASE NOTES --> - core - Fix `is_zero` becoming `False` on some expressions with `Add`. <!-- END RELEASE NOTES -->

[W] `u01` sympy/core/add.py (line 537)
```
+         iz = []

```
`u02` sympy/core/add.py (line 538)
```
-         im_or_z = False

-         im = False

```
>>> `u03` sympy/core/add.py (line 549)
```
-                 im = True

+                 iz.append(a)

```
`u04` sympy/core/add.py (line 551)
```
-                 im_or_z = True

+                 iz.append(a)

```
`u05` sympy/core/add.py (line 554)
```
+ 

```
`u06` sympy/core/add.py (line 556)
```
+ 

```
`u07` sympy/core/add.py (line 558)
```
+ 

+         if len(iz) == len(self.args):

+             return None

+ 

```
[W] `u08` sympy/core/add.py (line 559)
```
-         if b.is_zero:

-             if not im_or_z and not im:

-                 return True

-             if im and not im_or_z:

-                 return False

  ... (7 more lines)
```
`u09` sympy/core/add.py (line 567)
```
+         if rv_b and rv_c:

+             return True

+ 

+         return None

```

## Item 52  (django__django-14053)

**Issue:** HashedFilesMixin's post_process() yields multiple times for the same file Description As part of fixing #24452, the implementation of HashedFilesMixin (used by both ManifestStaticFilesStorage and CachedStaticFilesStorage) was changed such that it performs several passes against the found files, therefore ensuring that nested references between the files are correctly handled. Performing these several passes is both necessary and not a problem in itself, however at present post_process() returns (via yield) the same original filename multiple times back to collectstatic's collect(). For example using Django 1.11.5 with the contrib.admin app enabled: $ ./manage.py collectstatic --noinput | grep 'admin/css/base.css' Copying '/home/vagrant/python/lib/python2.7/site-packages/django/contrib/admin/static/admin/css/base.css' Post-processed 'admin/css/base.css' as 'admin/css/base.31652d31b392.css

[W] `u01` django/contrib/staticfiles/storage.py (line 228)
```
-         # Do a single pass first. Post-process all files once, then repeat for

-         # adjustable files.

+ 

+         # Adjustable files to yield at end, keyed by the original path.

+         processed_adjustable_paths = {}

  ... (3 more lines)
```
[W] `u02` django/contrib/staticfiles/storage.py (line 231)
```
-             yield name, hashed_name, processed

+             if name not in adjustable_paths or isinstance(processed, Exception):

+                 yield name, hashed_name, processed

+             else:

+                 processed_adjustable_paths[name] = (name, hashed_name, processed)

```
`u03` django/contrib/staticfiles/storage.py (line 238)
```
-                 yield name, hashed_name, processed

+                 # Overwrite since hashed_name may be newer.

+                 processed_adjustable_paths[name] = (name, hashed_name, processed)

```
>>> `u04` django/contrib/staticfiles/storage.py (line 250)
```
+         # Yield adjustable files with final, hashed name.

+         yield from processed_adjustable_paths.values()

+ 

```

## Item 53  (sympy__sympy-14711)

**Issue:** vector add 0 error ```python from sympy.physics.vector import ReferenceFrame, Vector from sympy import symbols sum([N.x, (0 * N.x)]) ``` gives ``` --------------------------------------------------------------------------- TypeError Traceback (most recent call last) <ipython-input-1-0b9155eecc0e> in <module>() 2 from sympy import symbols 3 N = ReferenceFrame('N') ----> 4 sum([N.x, (0 * N.x)]) /usr/local/lib/python3.6/site-packages/sympy/physics/vector/vector.py in __add__(self, other) 59 """The add operator for Vector. """ 60 #if other == 0: return self ---> 61 other = _check_vector(other) 62 return Vector(self.args + other.args) 63 /usr/local/lib/python3.6/site-packages/sympy/physics/vector/vector.py in _check_vector(other) 708 def _check_vector(other): 709 if not isinstance(other, Vector): --> 710 raise TypeError('A Vector must be supplied') 711 return other TypeError: A Vector must be

>>> `u05` sympy/core/function.py (line 1244)
```
-                 if isinstance(v, (collections.Iterable, Tuple, MatrixCommon, NDimArray)):

+                 if isinstance(v, (collections.abc.Iterable, Tuple, MatrixCommon, NDimArray)):

```
[W] `u12` sympy/physics/vector/vector.py (line 59)
```
+         if other == 0:

+             return self

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u03 sympy/core/containers.py; u04 sympy/core/expr.py; u06 sympy/matrices/common.py; u07 sympy/matrices/common.py; u08 sympy/matrices/matrices.py; u09 sympy/matrices/sparse.py; u10 sympy/physics/mechanics/linearize.py; u11 sympy/physics/units/util.py; u13 sympy/plotting/plot.py; u14 sympy/printing/conventions.py; u15 sympy/tensor/array/arrayop.py; u16 sympy/tensor/array/arrayop.py; u17 sympy/tensor/array/ndim_array.py; u18 sympy/tensor/array/ndim_array.py; u19 sympy/tensor/array/ndim_array.py; u20 sympy/tensor/array/ndim_array.py; u)

## Item 54  (sympy__sympy-15017)

**Issue:** `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).size 1 ``` This was tested in sympy 1.2-rc1 running in Python 3.6.6 `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).si

`u01` sympy/tensor/array/dense_ndim_array.py (line 71)
```
-         list_length = functools.reduce(lambda x, y: x*y, shape)

+         list_length = functools.reduce(lambda x, y: x*y, shape, 1)

```
[W] `u02` sympy/tensor/array/dense_ndim_array.py (line 151)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u03` sympy/tensor/array/dense_ndim_array.py (line 176)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u04` sympy/tensor/array/ndim_array.py (line 318)
```
+         if self.rank() == 0:

+             return self[()]

```
`u05` sympy/tensor/array/sparse_ndim_array.py (line 132)
```
-         loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
>>> `u06` sympy/tensor/array/sparse_ndim_array.py (line 169)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```

## Item 55  (django__django-11532)

**Issue:** Email messages crash on non-ASCII domain when email encoding is non-unicode. Description When the computer hostname is set in unicode (in my case "正宗"), the following test fails: ​https://github.com/django/django/blob/master/tests/mail/tests.py#L368 Specifically, since the encoding is set to iso-8859-1, Python attempts to convert all of the headers to that encoding, including the Message-ID header which has been set here: ​https://github.com/django/django/blob/master/django/core/mail/message.py#L260 This is not just a problem in the tests, Django should be handling the encoding of the message properly Steps to recreate: Set hostname to non iso-8859-1 value (i.e. hostname 正宗) run the mail tests Fix: have django.core.mail.utils or django.core.mail.message convert domain name to punycode before using Test: from unittest.mock import patch from django.core.mail import EmailMessage with patch(

>>> `u01` django/core/mail/message.py (line 18)
```
- from django.utils.encoding import force_str

+ from django.utils.encoding import force_str, punycode

```
`u02` django/core/mail/message.py (line 104)
```
-     try:

-         domain.encode('ascii')

-     except UnicodeEncodeError:

-         domain = domain.encode('idna').decode('ascii')

+     domain = punycode(domain)

```
[W] `u03` django/core/mail/utils.py (line 6)
```
+ from django.utils.encoding import punycode

+ 

```
[W] `u04` django/core/mail/utils.py (line 15)
```
-             self._fqdn = socket.getfqdn()

+             self._fqdn = punycode(socket.getfqdn())

```
[W] `u08` django/utils/encoding.py (line 220)
```
+ def punycode(domain):

+     """Return the Punycode of the given domain if it's non-ASCII."""

+     return domain.encode('idna').decode('ascii')

+ 

+ 

```
(other omitted units, not shown: u05 django/core/validators.py; u06 django/core/validators.py; u07 django/core/validators.py; u09 django/utils/html.py; u10 django/utils/html.py; u11 django/utils/html.py)

## Item 56  (django__django-13837)

**Issue:** Allow autoreloading of `python -m pkg_other_than_django runserver` Description (last modified by William Schwartz) ​django.utils.autoreload.get_child_arguments detects if Python was launched as python -m django. Currently it detects only when ​-m was passed specifically django (and only in Python environments in which __file__ is set on modules, which is ​not true of all Python environments). Like #32177, this ticket aims to remove one impediment to creating Django-based command-line utilities that have their own ​__main__ sub-module while overriding Django's built-in management commands—in this case, runserver. The fix, which I have submitted in the ​attached PR, is to use Python's ​documented way of determining if -m was used in get_child_arguments: The top-level __main__ module is always the entry point of a ​complete Python program. __main__.__spec__ is not None ​if and only if Pytho

`u01` django/utils/autoreload.py (line 217)
```
+ 

+     When Python is invoked with -m, the top-level __main__ module has a

+     __spec__ attribute whose parent is the module name that was used with -m.

+     Use that to preserve invocation like ``python -m mypkg`` when restarting

+     the child process. If __spec__ is not available (e.g. when running a

  ... (2 more lines)
```
[W] `u02` django/utils/autoreload.py (line 218)
```
+     import __main__ as _main

+ 

+     py_script = Path(sys.argv[0])

+     args = [sys.executable] + ['-W%s' % o for o in sys.warnoptions]

+ 

  ... (10 more lines)
```
`u03` django/utils/autoreload.py (line 220)
```
-     py_script = Path(sys.argv[0])

```
>>> `u04` django/utils/autoreload.py (line 222)
```
-     args = [sys.executable] + ['-W%s' % o for o in sys.warnoptions]

```

## Item 57  (django__django-11276)

**Issue:** Use Python stdlib html.escape() to in django.utils.html.escape() Description The function django.utils.html.escape() partially duplicates the Python stdlib function html.escape(). We can replace this duplication with wider community developed version. html.escape() has been available since Python 3.2: ​https://docs.python.org/3/library/html.html#html.escape This function is also faster than Django's. As Python bug ​https://bugs.python.org/issue18020 concludes, using .replace() can be faster than .translate(). This function gets called numerous times when rendering templates. After making the change locally, I saw the following improvement: master: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 50000 loops, best of 5: 4.03 usec per loop branch: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 100000 loops, best of 5: 2.45 u

[W] `u01` django/utils/html.py (line 2)
```
+ import html

```
`u02` django/utils/html.py (line 26)
```
- _html_escapes = {

-     ord('&'): '&amp;',

-     ord('<'): '&lt;',

-     ord('>'): '&gt;',

-     ord('"'): '&quot;',

  ... (3 more lines)
```
[W] `u03` django/utils/html.py (line 45)
```
-     return mark_safe(str(text).translate(_html_escapes))

+     return mark_safe(html.escape(str(text)))

```
`u04` django/utils/html.py (line 261)
```
-     def unescape(text):

-         """

-         If input URL is HTML-escaped, unescape it so that it can be safely fed

-         to smart_urlquote. For example:

-         http://example.com?x=1&amp;y=&lt;2&gt; => http://example.com?x=1&y=<2>

  ... (4 more lines)
```
`u05` django/utils/html.py (line 294)
```
-             middle_unescaped = unescape(middle)

+             middle_unescaped = html.unescape(middle)

```
`u06` django/utils/html.py (line 331)
```
-                 url = smart_urlquote(unescape(middle))

+                 url = smart_urlquote(html.unescape(middle))

```
>>> `u07` django/utils/html.py (line 333)
```
-                 url = smart_urlquote('http://%s' % unescape(middle))

+                 url = smart_urlquote('http://%s' % html.unescape(middle))

```

## Item 58  (django__django-11490)

**Issue:** Composed queries cannot change the list of columns with values()/values_list(). Description Composed queries cannot change the list of columns when values()/values_list() is evaluated multiple times, e.g. >>> ReservedName.objects.create(name='a', order=2) >>> qs1 = ReservedName.objects.all() >>> print(qs1.union(qs1).values_list('name', 'order').get()) ('a', 2) >>> print(qs1.union(qs1).values_list('order').get()) ('a', 2) (see ​compiler.py#L428-L433).

>>> `u01` django/db/models/sql/compiler.py (line 409)
```
+ 

```
[W] `u02` django/db/models/sql/compiler.py (line 411)
```
-         compilers = [

-             query.get_compiler(self.using, self.connection)

-             for query in self.query.combined_queries if not query.is_empty()

+         # Don't mutate queries stored in Query.combined_queries.

+         #

  ... (9 more lines)
```
[W] `u03` django/db/models/sql/compiler.py (line 415)
```
+ 

+         values_select = None

+         if self.query.values_select:

+             values_select = (

+                 *self.query.extra_select,

  ... (15 more lines)
```
[W] `u04` django/db/models/sql/compiler.py (line 416)
```
-             for query, compiler in zip(self.query.combined_queries, compilers):

+             for query, compiler in zip(combined_queries, compilers):

```
`u05` django/db/models/sql/compiler.py (line 424)
```
-                 # If the columns list is limited, then all combined queries

-                 # must have the same columns list. Set the selects defined on

-                 # the query on all combined queries, if not already set.

-                 if not compiler.query.values_select and self.query.values_select:

-                     compiler.query.set_values((

  ... (4 more lines)
```
`u06` django/db/models/sql/compiler.py (line 462)
```
- 

```

## Item 59  (django__django-13933)

**Issue:** ModelChoiceField does not provide value of invalid choice when raising ValidationError Description (last modified by Aaron Wiegel) Compared with ChoiceField and others, ModelChoiceField does not show the value of the invalid choice when raising a validation error. Passing in parameters with the invalid value and modifying the default error message for the code invalid_choice should fix this. From source code: class ModelMultipleChoiceField(ModelChoiceField): """A MultipleChoiceField whose choices are a model QuerySet.""" widget = SelectMultiple hidden_widget = MultipleHiddenInput default_error_messages = { 'invalid_list': _('Enter a list of values.'), 'invalid_choice': _('Select a valid choice. %(value)s is not one of the' ' available choices.'), 'invalid_pk_value': _('“%(pk)s” is not a valid value.') } ... class ModelChoiceField(ChoiceField): """A ChoiceField whose choices are a model Q

`u01` django/forms/models.py (line 1106)
```
-         'invalid_choice': _('The inline value did not match the parent instance.'),

+         'invalid_choice': _('The inline value %(value)s did not match the parent instance.'),

```
>>> `u02` django/forms/models.py (line 1133)
```
-             raise ValidationError(self.error_messages['invalid_choice'], code='invalid_choice')

+             raise ValidationError(self.error_messages['invalid_choice'], code='invalid_choice', params={'value': value})

```
`u03` django/forms/models.py (line 1190)
```
-         'invalid_choice': _('Select a valid choice. That choice is not one of'

-                             ' the available choices.'),

+         'invalid_choice': _('Select a valid choice. %(value)s is not one of the available choices.'),

```
[W] `u04` django/forms/models.py (line 1286)
```
-             raise ValidationError(self.error_messages['invalid_choice'], code='invalid_choice')

+             raise ValidationError(

+                 self.error_messages['invalid_choice'],

+                 code='invalid_choice',

+                 params={'value': value},

  ... (1 more lines)
```

## Item 60  (django__django-11276)

**Issue:** Use Python stdlib html.escape() to in django.utils.html.escape() Description The function django.utils.html.escape() partially duplicates the Python stdlib function html.escape(). We can replace this duplication with wider community developed version. html.escape() has been available since Python 3.2: ​https://docs.python.org/3/library/html.html#html.escape This function is also faster than Django's. As Python bug ​https://bugs.python.org/issue18020 concludes, using .replace() can be faster than .translate(). This function gets called numerous times when rendering templates. After making the change locally, I saw the following improvement: master: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 50000 loops, best of 5: 4.03 usec per loop branch: $ python -m timeit -s 'from django.utils.html import escape' 'escape(copyright)' 100000 loops, best of 5: 2.45 u

[W] `u01` django/utils/html.py (line 2)
```
+ import html

```
`u02` django/utils/html.py (line 26)
```
- _html_escapes = {

-     ord('&'): '&amp;',

-     ord('<'): '&lt;',

-     ord('>'): '&gt;',

-     ord('"'): '&quot;',

  ... (4 more lines)
```
[W] `u03` django/utils/html.py (line 45)
```
-     return mark_safe(str(text).translate(_html_escapes))

+     return mark_safe(html.escape(str(text)))

```
>>> `u04` django/utils/html.py (line 268)
```
-             '&gt;', '>').replace('&quot;', '"').replace('&#39;', "'")

+             '&gt;', '>').replace('&quot;', '"').replace('&#39;', "'").replace('&#x27;', "'")

```

## Item 61  (sympy__sympy-19495)

**Issue:** Strange/wrong? behaviour of subs with ConditionSet / ImageSet I'm not sure what to think of the following: ``` In [71]: solveset_real(Abs(x) - y, x) Out[71]: {x | x ∊ {-y, y} ∧ (y ∈ [0, ∞))} In [72]: _.subs(y, Rational(1,3)) Out[72]: {-1/3, 1/3} In [73]: imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers) Out[73]: {2⋅π⋅n + asin(y) | n ∊ ℤ} In [74]: ConditionSet(x, Contains(y, Interval(-1,1)), _) Out[74]: {x | x ∊ {2⋅π⋅n + asin(y) | n ∊ ℤ} ∧ (y ∈ [-1, 1])} In [75]: _.subs(y, Rational(1,3)) Out[75]: {1/3 | 1/3 ∊ {2⋅π⋅n + asin(1/3) | n ∊ ℤ} ∧ (1/3 ∈ {2⋅π⋅n + asin(1/3) | n ∊ ℤ})} In [78]: _74.xreplace({y: Rational(1,3)}) Out[78]: {2⋅π⋅n + asin(1/3) | n ∊ ℤ} In [80]: _74.subs({y: Rational(1,3)}, simultaneous=True) Out[80]: {2⋅π⋅n + asin(1/3) | n ∊ ℤ} ``` The first two outputs are completely as expected, but if I construct a similar ConditionSet with an ImageSet instead of a FiniteSet, a plain `

>>> `u01` sympy/sets/conditionset.py (line 82)
```
-     Notes

-     =====

- 

```
`u02` sympy/sets/conditionset.py (line 104)
```
-     and appears as a free symbol in the base set and the dummy symbol

+     appears as a free symbol in the base set and the dummy symbol

```
`u03` sympy/sets/conditionset.py (line 115)
```
+ 

```
[W] `u04` sympy/sets/conditionset.py (line 242)
```
-         cond = self.condition.subs(old, new)

-         base = self.base_set.subs(old, new)

-         if cond is S.true:

-             return ConditionSet(new, Contains(new, base), base)

-         return self.func(self.sym, cond, base)

  ... (8 more lines)
```

## Item 62  (django__django-11333)

**Issue:** Optimization: Multiple URLResolvers may be unintentionally be constructed by calls to `django.urls.resolvers.get_resolver` Description Multiple URLResolvers may be constructed by django.urls.resolvers.get_resolver if django.urls.base.set_urlconf has not yet been called, resulting in multiple expensive calls to URLResolver._populate. ​`get_resolver` constructs a new URLResolver, and caches it using functools.lru_cache. URLResolver instances can pre-compute a large amount of information about routes in ​`URLResolver._populate`, and they store those caches as instance variables. ​`set_urlconf` is called with when ​we first handle a request in `BaseHandler.get_response`. get_resolver has a number of call-sites. Most notably, ​`reverse`. Like the other call-sites, reverse calls get_resolver with the result of get_urlconf. If reverse (or anything else using get_resolver) is called both before 

`u01` django/urls/base.py (line 9)
```
- from .resolvers import get_ns_resolver, get_resolver

+ from .resolvers import _get_cached_resolver, get_ns_resolver, get_resolver

```
>>> `u02` django/urls/base.py (line 94)
```
-     get_resolver.cache_clear()

+     _get_cached_resolver.cache_clear()

```
`u03` django/urls/resolvers.py (line 65)
```
- @functools.lru_cache(maxsize=None)

```
[W] `u04` django/urls/resolvers.py (line 69)
```
+     return _get_cached_resolver(urlconf)

+ 

+ 

+ @functools.lru_cache(maxsize=None)

+ def _get_cached_resolver(urlconf):

```

## Item 63  (django__django-15741)

**Issue:** django.utils.formats.get_format should allow lazy parameter Description Commit [659d2421c7adb] (fixing #20296) triggered a regression when the date template filter (possibly others are affected too) receives a lazy string, like in some_date|date:_('Y-m-d'). This fails with: TypeError: getattr(): attribute name must be string in django.utils.formats.get_format.

[W] `u01` django/utils/formats.py (line 10)
```
+ from django.utils.encoding import force_str

```
[W] `u02` django/utils/formats.py (line 108)
```
+     format_type = force_str(format_type)

```
`u03` django/utils/formats.py (line 235)
```
+         format = force_str(format)

```
>>> `u04` django/utils/formats.py (line 239)
```
+         format = force_str(format)

```
`u05` django/utils/formats.py (line 243)
```
+         format = force_str(format)

```

## Item 64  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

`u01` sympy/stats/crv_types.py (line 49)
```
-                    Lambda, Basic, lowergamma, erf, erfc, I)

+                    Lambda, Basic, lowergamma, erf, erfc, I, uppergamma, hyper)

```
`u02` sympy/stats/crv_types.py (line 135)
```
+ 

```
[W] `u03` sympy/stats/crv_types.py (line 155)
```
+     def _cdf(self, x):

+         from sympy import asin

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < a),

  ... (4 more lines)
```
`u04` sympy/stats/crv_types.py (line 180)
```
-     >>> from sympy.stats import Arcsin, density

+     >>> from sympy.stats import Arcsin, density, cdf

```
`u05` sympy/stats/crv_types.py (line 192)
```
+     >>> cdf(X)(z)

+     Piecewise((0, a > z),

+             (2*asin(sqrt((-a + z)/(-a + b)))/pi, b >= z),

+             (1, True))

+ 

  ... (1 more lines)
```
`u06` sympy/stats/crv_types.py (line 605)
```
-                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x>=0),

+                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x >= 0),

```
`u07` sympy/stats/crv_types.py (line 672)
```
+     def _cdf(self, x):

+         p, a, b = self.p, self.a, self.b

+         return Piecewise(((S.One + (S(x)/b)**-a)**-p, x>=0),

+                     (S.Zero, True))

+ 

```
`u08` sympy/stats/crv_types.py (line 700)
```
-     >>> from sympy.stats import Dagum, density

+     >>> from sympy.stats import Dagum, density, cdf

```
`u09` sympy/stats/crv_types.py (line 713)
```
+     >>> cdf(X)(z)

+     Piecewise(((1 + (z/b)**(-a))**(-p), z >= 0), (0, True))

+ 

+ 

```
`u10` sympy/stats/crv_types.py (line 724)
```
+ 

```
`u11` sympy/stats/crv_types.py (line 788)
```
-     return rv(name, GammaDistribution, (k, 1/l))

+     return rv(name, GammaDistribution, (k, S.One/l))

```
`u12` sympy/stats/crv_types.py (line 811)
```
-                 (S.One - exp(-self.rate*x), x>=0),

+                 (S.One - exp(-self.rate*x), x >= 0),

```
`u13` sympy/stats/crv_types.py (line 1044)
```
+     def _cdf(self, x):

+         a, s, m = self.a, self.s, self.m

+         return Piecewise((exp(-((x-m)/s)**(-a)), x >= m),

+                         (S.Zero, True))

+ 

```
`u14` sympy/stats/crv_types.py (line 1071)
```
-     >>> from sympy.stats import Frechet, density, E, std

+     >>> from sympy.stats import Frechet, density, E, std, cdf

```
`u15` sympy/stats/crv_types.py (line 1084)
```
+     >>> cdf(X)(z)

+      Piecewise((exp(-((-m + z)/s)**(-a)), m <= z), (0, True))

+ 

```
`u16` sympy/stats/crv_types.py (line 1113)
```
+     def _cdf(self, x):

+         k, theta = self.k, self.theta

+         return Piecewise(

+                     (lowergamma(k, S(x)/theta)/gamma(k), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u17` sympy/stats/crv_types.py (line 1188)
```
+ 

```
`u18` sympy/stats/crv_types.py (line 1202)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise((uppergamma(a,b/x)/gamma(a), x > 0),

+                         (S.Zero, True))

+ 

  ... (1 more lines)
```
`u19` sympy/stats/crv_types.py (line 1246)
```
+     >>> cdf(X)(z)

+     Piecewise((uppergamma(a, b/z)/gamma(a), z > 0), (0, True))

+ 

+ 

```
`u20` sympy/stats/crv_types.py (line 1257)
```
+ 

```
`u21` sympy/stats/crv_types.py (line 1325)
```
+ 

```
`u22` sympy/stats/crv_types.py (line 1373)
```
+ 

```
`u23` sympy/stats/crv_types.py (line 1387)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < S.Zero),

+             (1 - (1 - x**a)**b, x <= S.One),

  ... (3 more lines)
```
`u24` sympy/stats/crv_types.py (line 1412)
```
-     >>> from sympy.stats import Kumaraswamy, density, E, variance

+     >>> from sympy.stats import Kumaraswamy, density, E, variance, cdf

```
`u25` sympy/stats/crv_types.py (line 1427)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0),

+             (-(-z**a + 1)**b + 1, z <= 1),

+             (1, True))

```
`u26` sympy/stats/crv_types.py (line 1447)
```
+     def _cdf(self, x):

+         mu, b = self.mu, self.b

+         return Piecewise(

+                     (S.Half*exp((x - mu)/b), x < mu),

+                     (S.One - S.Half*exp(-(x - mu)/b), x >= mu)

  ... (2 more lines)
```
`u27` sympy/stats/crv_types.py (line 1471)
```
-     >>> from sympy.stats import Laplace, density

+     >>> from sympy.stats import Laplace, density, cdf

```
`u28` sympy/stats/crv_types.py (line 1483)
```
+     >>> cdf(X)(z)

+     Piecewise((exp((-mu + z)/b)/2, mu > z),

+             (-exp((mu - z)/b)/2 + 1, True))

+ 

```
`u29` sympy/stats/crv_types.py (line 1503)
```
+     def _cdf(self, x):

+         mu, s = self.mu, self.s

+         return S.One/(1 + exp(-(x - mu)/s))

+ 

```
`u30` sympy/stats/crv_types.py (line 1527)
```
-     >>> from sympy.stats import Logistic, density

+     >>> from sympy.stats import Logistic, density, cdf

```
`u31` sympy/stats/crv_types.py (line 1539)
```
+     >>> cdf(X)(z)

+     1/(exp((mu - z)/s) + 1)

+ 

```
`u32` sympy/stats/crv_types.py (line 1567)
```
-                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x>0),

+                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x > 0),

```
`u33` sympy/stats/crv_types.py (line 1713)
```
+     def _cdf(self, x):

+         mu, omega = self.mu, self.omega

+         return Piecewise(

+                     (lowergamma(mu, (mu/omega)*x**2)/gamma(mu), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u34` sympy/stats/crv_types.py (line 1740)
```
-     >>> from sympy.stats import Nakagami, density, E, variance

+     >>> from sympy.stats import Nakagami, density, E, variance, cdf

```
`u35` sympy/stats/crv_types.py (line 1769)
```
+     >>> cdf(X)(z)

+     Piecewise((lowergamma(mu, mu*z**2/omega)/gamma(mu), z > 0),

+             (0, True))

+ 

+ 

```
`u36` sympy/stats/crv_types.py (line 1948)
```
+ 

```
`u37` sympy/stats/crv_types.py (line 2039)
```
+ 

```
`u38` sympy/stats/crv_types.py (line 2229)
```
+     def _cdf(self, x):

+         nu = self.nu

+         return S.Half + x*gamma((nu+1)/2)*hyper((S.Half, (nu+1)/2),

+                                 (S(3)/2,), -x**2/nu)/(sqrt(pi*nu)*gamma(nu/2))

+ 

```
`u39` sympy/stats/crv_types.py (line 2254)
```
-     >>> from sympy.stats import StudentT, density, E, variance

+     >>> from sympy.stats import StudentT, density, E, variance, cdf

```
`u40` sympy/stats/crv_types.py (line 2276)
```
+     >>> cdf(X)(z)

+     1/2 + z*gamma(nu/2 + 1/2)*hyper((1/2, nu/2 + 1/2), (3/2,),

+                                 -z**2/nu)/(sqrt(pi)*sqrt(nu)*gamma(nu/2))

+ 

+ 

```
`u41` sympy/stats/crv_types.py (line 2288)
```
+ 

```
>>> `u42` sympy/stats/crv_types.py (line 2299)
```
+ 

```
`u43` sympy/stats/crv_types.py (line 2556)
```
+     def _cdf(self, x):

+         n = self.n

+         k = Dummy("k")

+         return Piecewise((S.Zero, x < 0),

+                         (1/factorial(n)*Sum((-1)**k*binomial(n, k)*(x - k)**(n),

  ... (2 more lines)
```
`u44` sympy/stats/crv_types.py (line 2584)
```
-     >>> from sympy.stats import UniformSum, density

+     >>> from sympy.stats import UniformSum, density, cdf

```
`u45` sympy/stats/crv_types.py (line 2605)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0), (Sum((-1)**_k*(-_k + z)**n*binomial(n, _k),

+                     (_k, 0, floor(z)))/factorial(n), n >= z), (1, True))

+ 

+ 

  ... (7 more lines)
```

## Item 65  (django__django-11532)

**Issue:** Email messages crash on non-ASCII domain when email encoding is non-unicode. Description When the computer hostname is set in unicode (in my case "正宗"), the following test fails: ​https://github.com/django/django/blob/master/tests/mail/tests.py#L368 Specifically, since the encoding is set to iso-8859-1, Python attempts to convert all of the headers to that encoding, including the Message-ID header which has been set here: ​https://github.com/django/django/blob/master/django/core/mail/message.py#L260 This is not just a problem in the tests, Django should be handling the encoding of the message properly Steps to recreate: Set hostname to non iso-8859-1 value (i.e. hostname 正宗) run the mail tests Fix: have django.core.mail.utils or django.core.mail.message convert domain name to punycode before using Test: from unittest.mock import patch from django.core.mail import EmailMessage with patch(

`u01` django/core/mail/message.py (line 18)
```
- from django.utils.encoding import force_str

+ from django.utils.encoding import force_str, punycode

```
>>> `u02` django/core/mail/message.py (line 104)
```
-     try:

-         domain.encode('ascii')

-     except UnicodeEncodeError:

-         domain = domain.encode('idna').decode('ascii')

+     domain = punycode(domain)

```
[W] `u03` django/core/mail/utils.py (line 6)
```
+ from django.utils.encoding import punycode

+ 

```
[W] `u04` django/core/mail/utils.py (line 15)
```
-             self._fqdn = socket.getfqdn()

+             self._fqdn = punycode(socket.getfqdn())

```
[W] `u08` django/utils/encoding.py (line 220)
```
+ def punycode(domain):

+     """Return the Punycode of the given domain if it's non-ASCII."""

+     return domain.encode('idna').decode('ascii')

+ 

+ 

```
(other omitted units, not shown: u05 django/core/validators.py; u06 django/core/validators.py; u07 django/core/validators.py; u09 django/utils/html.py; u10 django/utils/html.py; u11 django/utils/html.py)

## Item 66  (django__django-16560)

**Issue:** Allow to customize the code attribute of ValidationError raised by BaseConstraint.validate Description It is currently possible to customize the violation_error_message of a ValidationError raised by a constraint but not the code. I'd like to add a new violation_error_message parameter to BaseConstraint to allow to easily add one. Currently, to achieve the same result, you have to subclass the constraint to tweak validate to catch and reraise the ValidationError. Since the documentation recommends to Provide a descriptive error code to the constructor: when raising a ValidationError in ​https://docs.djangoproject.com/en/4.1/ref/forms/validation/#raising-validationerror , I think it would make sense to provide this possibility for errors raised by constraints. If you think it would be a good idea, I'd be happy to work on a PR.

`u01` django/contrib/postgres/constraints.py (line 35)
```
+         violation_error_code=None,

```
`u02` django/contrib/postgres/constraints.py (line 62)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(name=name, violation_error_message=violation_error_message, violation_error_code=violation_error_code)

```
`u03` django/contrib/postgres/constraints.py (line 152)
```
+                 and self.violation_error_code == other.violation_error_code

```
`u04` django/contrib/postgres/constraints.py (line 156)
```
-         return "<%s: index_type=%s expressions=%s name=%s%s%s%s%s>" % (

+         return "<%s: index_type=%s expressions=%s name=%s%s%s%s%s%s>" % (

```
`u05` django/contrib/postgres/constraints.py (line 170)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 else " violation_error_code=%r" % self.violation_error_code

+             ),

```
`u06` django/contrib/postgres/constraints.py (line 206)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(self.get_violation_error_message(), code=self.violation_error_code)

```
>>> `u07` django/contrib/postgres/constraints.py (line 211)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(self.get_violation_error_message(), code=self.violation_error_code)

```
[W] `u08` django/db/models/constraints.py (line 21)
```
+     violation_error_code = None

```
[W] `u09` django/db/models/constraints.py (line 24)
```
-     def __init__(self, *args, name=None, violation_error_message=None):

+     def __init__(self, *args, name=None, violation_error_message=None, violation_error_code=None):

```
[W] `u10` django/db/models/constraints.py (line 36)
```
+         self.violation_error_code = violation_error_code

```
[W] `u12` django/db/models/constraints.py (line 76)
```
+         if self.violation_error_code is not None:

+             kwargs["violation_error_code"] = self.violation_error_code

```
[W] `u13` django/db/models/constraints.py (line 84)
```
-     def __init__(self, *, check, name, violation_error_message=None):

+     def __init__(self, *, check, name, violation_error_message=None, violation_error_code=None):

```
[W] `u14` django/db/models/constraints.py (line 90)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(name=name, violation_error_message=violation_error_message, violation_error_code=violation_error_code)

```
[W] `u15` django/db/models/constraints.py (line 114)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(self.get_violation_error_message(), code=self.violation_error_code)

```
[W] `u16` django/db/models/constraints.py (line 119)
```
-         return "<%s: check=%s name=%s%s>" % (

+         return "<%s: check=%s name=%s%s%s>" % (

```
[W] `u17` django/db/models/constraints.py (line 129)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 else " violation_error_code=%r" % self.violation_error_code

+             ),

```
[W] `u18` django/db/models/constraints.py (line 137)
```
+                 and self.violation_error_code == other.violation_error_code

```
[W] `u19` django/db/models/constraints.py (line 166)
```
+         violation_error_code=None,

```
[W] `u20` django/db/models/constraints.py (line 215)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(name=name, violation_error_message=violation_error_message, violation_error_code=violation_error_code)

```
[W] `u21` django/db/models/constraints.py (line 295)
```
-         return "<%s:%s%s%s%s%s%s%s%s>" % (

+         return "<%s:%s%s%s%s%s%s%s%s%s>" % (

```
[W] `u22` django/db/models/constraints.py (line 310)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 else " violation_error_code=%r" % self.violation_error_code

+             ),

```
[W] `u23` django/db/models/constraints.py (line 323)
```
+                 and self.violation_error_code == other.violation_error_code

```
[W] `u25` django/db/models/constraints.py (line 394)
```
-                                 instance.unique_error_message(model, self.fields)

+                                 instance.unique_error_message(model, self.fields),

+                                 code=self.violation_error_code

```
[W] `u26` django/db/models/constraints.py (line 402)
```
-                     raise ValidationError(self.get_violation_error_message())

+                     raise ValidationError(self.get_violation_error_message(), code=self.violation_error_code)

```
(other omitted units, not shown: u11 django/db/models/constraints.py; u24 django/db/models/constraints.py)

## Item 67  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

`u01` sympy/combinatorics/permutations.py (line 168)
```
+ 

```
`u02` sympy/combinatorics/permutations.py (line 212)
```
+ 

```
`u03` sympy/combinatorics/permutations.py (line 463)
```
+ 

```
[W] `u04` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u05` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u06` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

+             if isinstance(a, cls):  # g

```
[W] `u07` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
`u08` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u09` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
`u10` sympy/combinatorics/permutations.py (line 880)
```
- 

```
`u11` sympy/combinatorics/permutations.py (line 920)
```
-         size = len(aform)

-         obj = Basic.__new__(cls, aform)

-         obj._array_form = aform

-         obj._size = size

-         return obj

```
[W] `u12` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+         return cls._af_new(aform)

+ 

+     @classmethod

  ... (1 more lines)
```
[W] `u13` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u14` sympy/combinatorics/permutations.py (line 1161)
```
-         rv = Perm.unrank_lex(self.size, rank)

+         rv = self.unrank_lex(self.size, rank)

```
`u15` sympy/combinatorics/permutations.py (line 1221)
```
-     @staticmethod

-     def rmul_with_af(*args):

+     @classmethod

+     def rmul_with_af(cls, *args):

```
`u16` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

+         rv = cls._af_new(_af_rmuln(*a))

```
`u17` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         return self._af_new(_af_rmul(a, b))

```
`u18` sympy/combinatorics/permutations.py (line 1240)
```
-         """This is needed to coerse other to Permutation in rmul."""

-         return Perm(other)*self

+         """This is needed to coerce other to Permutation in rmul."""

+         cls = type(self)

+         return cls(other)*self

```
[W] `u19` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
`u20` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u22` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
[W] `u23` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u24` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u25` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return self._af_new(id_perm)

```
`u26` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return self.unrank_nonlex(self.size, r + 1)

```
[W] `u27` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u28` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u29` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u30` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u31` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
`u32` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls(perm)

```
[W] `u33` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u34` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u35` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u36` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u37` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
>>> `u38` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 68  (django__django-16136)

**Issue:** object HttpResponseNotAllowed can't be used in 'await' expression Description When defining a simple View subclass with only an async "post" method, GET requests to this view cause the following exception: [29/Sep/2022 07:50:48] "GET /demo HTTP/1.1" 500 81134 Method Not Allowed (GET): /demo Internal Server Error: /demo Traceback (most recent call last): File "/home/alorence/.cache/pypoetry/virtualenvs/dj-bug-demo-FlhD0jMY-py3.10/lib/python3.10/site-packages/django/core/handlers/exception.py", line 55, in inner response = get_response(request) File "/home/alorence/.cache/pypoetry/virtualenvs/dj-bug-demo-FlhD0jMY-py3.10/lib/python3.10/site-packages/django/core/handlers/base.py", line 197, in _get_response response = wrapped_callback(request, *callback_args, **callback_kwargs) File "/home/alorence/.cache/pypoetry/virtualenvs/dj-bug-demo-FlhD0jMY-py3.10/lib/python3.10/site-packages/asgiref/s

>>> `u01` django/views/generic/base.py (line 144)
```
+         print("http_method_not_allowed called with method:", request.method)

```
[W] `u02` django/views/generic/base.py (line 150)
```
+         if self.view_is_async:

+             async def func():

+                 return HttpResponseNotAllowed(self._allowed_methods())

+             return func()

+         else:

  ... (1 more lines)
```
`u03` test_async_view.py (line 0)
```
+ from django.conf import settings

+ 

+ settings.configure(

+ 

+     DEBUG=True,

  ... (38 more lines)
```

## Item 69  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u06` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u07` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u12` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u18` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         return not self == other

```
>>> `u29` sympy/polys/domains/expressiondomain.py (line 121)
```
-             return not f.__eq__(g)

+             return not f == g

```
(other omitted units, not shown: u03 sympy/core/basic.py; u04 sympy/core/exprtools.py; u05 sympy/core/exprtools.py; u08 sympy/core/numbers.py; u09 sympy/core/numbers.py; u10 sympy/core/numbers.py; u11 sympy/core/numbers.py; u14 sympy/core/numbers.py; u15 sympy/core/numbers.py; u16 sympy/core/numbers.py; u17 sympy/core/numbers.py; u19 sympy/core/numbers.py; u20 sympy/core/numbers.py; u21 sympy/geometry/entity.py; u22 sympy/physics/optics/medium.py; u23 sympy/physics/optics/medium.py; u24 sympy/physics/vector/dyadic.py; u25 sympy/physics/vector/frame.py; u26 sympy/physics/vector/vector.py; u27 sympy/polys/agca/modules.py; u28 s)

## Item 70  (sympy__sympy-15345)

**Issue:** mathematica_code gives wrong output with Max If I run the code ``` x = symbols('x') mathematica_code(Max(x,2)) ``` then I would expect the output `'Max[x,2]'` which is valid Mathematica code but instead I get `'Max(2, x)'` which is not valid Mathematica code.

>>> `u01` sympy/printing/mathematica.py (line 33)
```
- 

+     "Max": [(lambda *x: True, "Max")],

+     "Min": [(lambda *x: True, "Min")],

```
[W] `u02` sympy/printing/mathematica.py (line 103)
```
+     _print_MinMaxBase = _print_Function

+ 

```

## Item 71  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

[W] `u11` sympy/stats/crv_types.py (line 49)
```
-                    Lambda, Basic, lowergamma, erf, erfc, I)

+                    Lambda, Basic, lowergamma, erf, erfc, I, asin, uppergamma, hyper, Min, Max)

```
[W] `u12` sympy/stats/crv_types.py (line 155)
```
+ 

+     def _cdf(self, x):

+         return Piecewise(

+             (S.Zero, x < self.a),

+             (2/pi * asin(sqrt((x - self.a)/(self.b - self.a))), x <= self.b),

  ... (1 more lines)
```
`u13` sympy/stats/crv_types.py (line 673)
```
+ 

+     def _cdf(self, x):

+         p, a, b = self.p, self.a, self.b

+         return Piecewise(

+             ((1 + (x/b)**(-a))**(-p), x >= 0),

  ... (1 more lines)
```
`u14` sympy/stats/crv_types.py (line 788)
```
-     return rv(name, GammaDistribution, (k, 1/l))

+     return rv(name, GammaDistribution, (k, S.One/l))

```
`u15` sympy/stats/crv_types.py (line 1044)
```
+ 

+     def _cdf(self, x):

+         a, s, m = self.a, self.s, self.m

+         return Piecewise(

+             (exp(-((x - m)/s)**(-a)), x > m),

  ... (1 more lines)
```
`u16` sympy/stats/crv_types.py (line 1110)
```
+ 

+     def _cdf(self, x):

+         k, theta = self.k, self.theta

+         return Piecewise(

+             (lowergamma(k, x/theta)/gamma(k), x >= 0),

  ... (1 more lines)
```
>>> `u17` sympy/stats/crv_types.py (line 1202)
```
+ 

+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (uppergamma(a, b/x)/gamma(a), x > 0),

+             (S.Zero, True))

```
`u18` sympy/stats/crv_types.py (line 1387)
```
+ 

+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < 0),

  ... (2 more lines)
```
`u19` sympy/stats/crv_types.py (line 1448)
```
+ 

+     def _cdf(self, x):

+         mu, b = self.mu, self.b

+         return Piecewise(

+             (S.Half*exp((x - mu)/b), x < mu),

  ... (1 more lines)
```
`u20` sympy/stats/crv_types.py (line 1504)
```
+ 

+     def _cdf(self, x):

+         mu, s = self.mu, self.s

+         return 1/(1 + exp(-(x - mu)/s))

```
`u21` sympy/stats/crv_types.py (line 1714)
```
+ 

+     def _cdf(self, x):

+         mu, omega = self.mu, self.omega

+         return Piecewise(

+             (lowergamma(mu, (mu/omega)*x**2)/gamma(mu), x >= 0),

  ... (1 more lines)
```
`u22` sympy/stats/crv_types.py (line 2230)
```
+ 

+     def _cdf(self, x):

+         nu = self.nu

+         return S.Half + x*gamma((nu + 1)/2)/(sqrt(nu*pi)*gamma(nu/2)) *             hyper((S.Half, (nu + 1)/2), (S(3)/2,), -x**2/nu)

```
`u23` sympy/stats/crv_types.py (line 2558)
```
+ 

+     def _cdf(self, x):

+         n = self.n

+         k = Dummy("k")

+         return Piecewise(

  ... (3 more lines)
```
(other omitted units, not shown: u01 sympy/core/basic.py; u02 sympy/core/containers.py; u03 sympy/core/containers.py; u04 sympy/core/function.py; u05 sympy/core/function.py; u06 sympy/matrices/matrices.py; u07 sympy/matrices/matrices.py; u08 sympy/matrices/sparse.py; u09 sympy/matrices/sparse.py; u10 sympy/plotting/plot.py; u24 sympy/vector/coordsysrect.py; u25 sympy/vector/coordsysrect.py)

## Item 72  (django__django-11133)

**Issue:** HttpResponse doesn't handle memoryview objects Description I am trying to write a BinaryField retrieved from the database into a HttpResponse. When the database is Sqlite this works correctly, but Postgresql returns the contents of the field as a memoryview object and it seems like current Django doesn't like this combination: from django.http import HttpResponse # String content response = HttpResponse("My Content") response.content # Out: b'My Content' # This is correct # Bytes content response = HttpResponse(b"My Content") response.content # Out: b'My Content' # This is also correct # memoryview content response = HttpResponse(memoryview(b"My Content")) response.content # Out: b'<memory at 0x7fcc47ab2648>' # This is not correct, I am expecting b'My Content'

[W] `u01` django/http/response.py (line 231)
```
-         if isinstance(value, bytes):

+         if isinstance(value, (bytes, memoryview)):

```
>>> `u02` django/http/response.py (line 311)
```
-         if hasattr(value, '__iter__') and not isinstance(value, (bytes, str)):

+         if hasattr(value, '__iter__') and not isinstance(value, (bytes, memoryview, str)):

```

## Item 73  (django__django-15741)

**Issue:** django.utils.formats.get_format should allow lazy parameter Description Commit [659d2421c7adb] (fixing #20296) triggered a regression when the date template filter (possibly others are affected too) receives a lazy string, like in some_date|date:_('Y-m-d'). This fails with: TypeError: getattr(): attribute name must be string in django.utils.formats.get_format.

[W] `u01` django/utils/formats.py (line 10)
```
+ from django.utils.encoding import force_str

```
[W] `u02` django/utils/formats.py (line 108)
```
+     format_type_str = force_str(format_type)

```
`u03` django/utils/formats.py (line 115)
```
-     cache_key = (format_type, lang)

+     if lang is not None:

+         lang = force_str(lang)

+     cache_key = (format_type_str, lang)

```
[W] `u04` django/utils/formats.py (line 127)
```
-             val = getattr(module, format_type, None)

+             val = getattr(module, format_type_str, None)

```
`u05` django/utils/formats.py (line 131)
```
-         if format_type not in FORMAT_SETTINGS:

+         if format_type_str not in FORMAT_SETTINGS:

```
>>> `u06` django/utils/formats.py (line 133)
```
-         val = getattr(settings, format_type)

-     elif format_type in ISO_INPUT_FORMATS:

+         val = getattr(settings, format_type_str)

+     elif format_type_str in ISO_INPUT_FORMATS:

```
`u07` django/utils/formats.py (line 138)
```
-         for iso_input in ISO_INPUT_FORMATS.get(format_type, ()):

+         for iso_input in ISO_INPUT_FORMATS.get(format_type_str, ()):

```

## Item 74  (sympy__sympy-15017)

**Issue:** `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).size 1 ``` This was tested in sympy 1.2-rc1 running in Python 3.6.6 `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).si

`u01` sympy/tensor/array/dense_ndim_array.py (line 71)
```
-         list_length = functools.reduce(lambda x, y: x*y, shape)

+         list_length = functools.reduce(lambda x, y: x*y, shape, 1)

```
[W] `u02` sympy/tensor/array/dense_ndim_array.py (line 151)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u03` sympy/tensor/array/dense_ndim_array.py (line 176)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u04` sympy/tensor/array/ndim_array.py (line 318)
```
+         if self.rank() == 0:

+             return self[()]

```
>>> `u05` sympy/tensor/array/sparse_ndim_array.py (line 132)
```
-         loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u06` sympy/tensor/array/sparse_ndim_array.py (line 169)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```

## Item 75  (django__django-13344)

**Issue:** Coroutine passed to the first middleware's process_response() instead of HttpResponse. Description Like the title says, using ASGI (+ uvicorn in my case), the first middleware (according to the list in settings.py) receives a coroutine as its response parameter, while all other middlewares down the line receive a django.http.response.HttpResponse object. This seems to have caused an issue in the django-cors-headers package which is often placed first in order: ​https://github.com/adamchainz/django-cors-headers/issues/558 How to reproduce: Set up a django 3.1 project with an async server (uvicorn in my case) Create a dummy class-based middleware that prints the types of arguments it receives in its process_response method: class DummyMiddleware(MiddlewareMixin): def process_response(self, request, response): print(request.__class__, response.__class__) Set up the middleware as the first o

[W] `u02` django/middleware/cache.py (line 66)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
`u03` django/middleware/cache.py (line 72)
```
-         self.get_response = get_response

```
[W] `u04` django/middleware/cache.py (line 130)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
`u05` django/middleware/cache.py (line 134)
```
-         self.get_response = get_response

```
[W] `u06` django/middleware/cache.py (line 175)
```
-         self._get_response_none_deprecation(get_response)

-         self.get_response = get_response

+         super().__init__(get_response)

```
`u07` django/middleware/cache.py (line 186)
```
+             self.key_prefix = key_prefix

```
`u08` django/middleware/cache.py (line 187)
```
-             key_prefix = settings.CACHE_MIDDLEWARE_KEY_PREFIX

-         self.key_prefix = key_prefix

- 

+             pass

```
>>> `u09` django/middleware/cache.py (line 194)
```
+             self.cache_alias = cache_alias

+             self.cache = caches[self.cache_alias]

```
`u10` django/middleware/cache.py (line 195)
```
-             cache_alias = settings.CACHE_MIDDLEWARE_ALIAS

-         self.cache_alias = cache_alias

+             pass

```
`u11` django/middleware/cache.py (line 198)
```
-         if cache_timeout is None:

-             cache_timeout = settings.CACHE_MIDDLEWARE_SECONDS

-         self.cache_timeout = cache_timeout

+         if cache_timeout is not None:

+             self.cache_timeout = cache_timeout

```
`u12` django/middleware/cache.py (line 202)
```
-         self.cache = caches[self.cache_alias]

```
[W] `u13` django/middleware/security.py (line 11)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
(other omitted units, not shown: u01 django/contrib/sessions/middleware.py; u14 django/middleware/security.py)

## Item 76  (sympy__sympy-20154)

**Issue:** partitions() reusing the output dictionaries The partitions() iterator in sympy.utilities.iterables reuses the output dictionaries. There is a caveat about it in the docstring. I'm wondering if it's really that important for it to do this. It shouldn't be that much of a performance loss to copy the dictionary before yielding it. This behavior is very confusing. It means that something as simple as list(partitions()) will give an apparently wrong result. And it can lead to much more subtle bugs if the partitions are used in a nontrivial way.

>>> `u01` sympy/utilities/iterables.py (line 1740)
```
-     Note that the _same_ dictionary object is returned each time.

-     This is for speed:  generating each partition goes quickly,

-     taking constant time, independent of n.

+     The returned dictionaries are independent objects and can be stored

+     directly:

```
`u02` sympy/utilities/iterables.py (line 1744)
```
-     >>> [p for p in partitions(6, k=2)]

-     [{1: 6}, {1: 6}, {1: 6}, {1: 6}]

- 

-     If you want to build a list of the returned dictionaries then

-     make a copy of them:

  ... (9 more lines)
```
`u03` sympy/utilities/iterables.py (line 1804)
```
-         yield sum(ms.values()), ms

+         yield sum(ms.values()), ms.copy()

```
[W] `u04` sympy/utilities/iterables.py (line 1806)
```
-         yield ms

- 

+         yield ms.copy()

```
`u05` sympy/utilities/iterables.py (line 1844)
```
-             yield sum(ms.values()), ms

+             yield sum(ms.values()), ms.copy()

```
[W] `u06` sympy/utilities/iterables.py (line 1846)
```
-             yield ms

- 

+             yield ms.copy()

```

## Item 77  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

[W] `u01` sympy/stats/crv_types.py (line 49)
```
-                    Lambda, Basic, lowergamma, erf, erfc, I)

+                    Lambda, Basic, lowergamma, uppergamma, erf, erfc, I, asin)

```
[W] `u02` sympy/stats/crv_types.py (line 155)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         expr = 2/pi*asin(sqrt((x - a)/(b - a)))

+         return Piecewise(

+             (0, x < a),

  ... (5 more lines)
```
[W] `u03` sympy/stats/crv_types.py (line 672)
```
+     def _cdf(self, x):

+         # CDF: (1 + (x/b)**(-a))**(-p) for x>0

+         p, a, b = self.p, self.a, self.b

+         expr = (1 + (x/b)**(-a))**(-p)

+         return Piecewise((expr, x > 0), (0, True))

  ... (2 more lines)
```
[W] `u04` sympy/stats/crv_types.py (line 1044)
```
+     def _cdf(self, x):

+         a, s, m = self.a, self.s, self.m

+         expr = exp(-((x - m)/s)**(-a))

+         return Piecewise((expr, x >= m), (0, True))

+ 

  ... (1 more lines)
```
`u05` sympy/stats/crv_types.py (line 1113)
```
+     def _cdf(self, x):

+         k, theta = self.k, self.theta

+         return Piecewise((lowergamma(k, x/theta)/gamma(k), x >= 0), (0, True))

+ 

```
`u06` sympy/stats/crv_types.py (line 1202)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise((uppergamma(a, b/x)/gamma(a), x > 0), (0, True))

+ 

+ 

```
[W] `u07` sympy/stats/crv_types.py (line 1387)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         expr = 1 - (1 - x**a)**b

+         return Piecewise((expr, And(x >= 0, x <= 1)), (0, True))

+ 

  ... (1 more lines)
```
>>> `u08` sympy/stats/crv_types.py (line 1447)
```
+     def _cdf(self, x):

+         mu, b = self.mu, self.b

+         return Piecewise(

+             (S.Half*exp((x - mu)/b), x < mu),

+             (1 - S.Half*exp(-(x - mu)/b), True)

+         )

+ 

+ 

```
`u09` sympy/stats/crv_types.py (line 1503)
```
+     def _cdf(self, x):

+         mu, s = self.mu, self.s

+         return 1/(1 + exp(-(x - mu)/s))

+ 

+ 

```
[W] `u10` sympy/stats/crv_types.py (line 1713)
```
+     def _cdf(self, x):

+         mu, omega = self.mu, self.omega

+         expr = lowergamma(mu, mu/omega*x**2)/gamma(mu)

+         return Piecewise((expr, x >= 0), (0, True))

+ 

  ... (1 more lines)
```

## Item 78  (django__django-14631)

**Issue:** BaseForm's _clean_fields() and changed_data should access values via BoundField Description (last modified by Chris Jerdonek) While working on #32917, I noticed that ​BaseForm._clean_fields() and ​BaseForm.changed_data don't currently access their values through a BoundField object. It would be better for consistency if they did, and to reduce the number of code paths. One consequence of the current code is that form._clean_fields() can return a different value from form[name].initial when they should be the same. This case is almost, but not quite, covered by ​test_datetime_clean_initial_callable_disabled() (the test can be adjusted to cover this case). As part of this ticket and in line with accessing data through the BoundField objects, I noticed that the code would also be simpler if the per-field logic of changed_data() were moved into a method of the BoundField class. It could be c

[W] `u04` django/forms/forms.py (line 145)
```
+     def _bound_items(self):

+         """Yield (name, bf) pairs, where bf is a BoundField object."""

+         for name in self.fields:

+             yield name, self[name]

+ 

```
`u05` django/forms/forms.py (line 146)
```
+         """Yield the form's fields as BoundField objects."""

```
`u06` django/forms/forms.py (line 199)
```
-     def _field_data_value(self, field, html_name):

-         return self._widget_data_value(field.widget, html_name)

- 

```
`u07` django/forms/forms.py (line 208)
```
-         for name, field in self.fields.items():

+         for name, bf in self._bound_items():

+             field = bf.field

```
>>> `u08` django/forms/forms.py (line 210)
```
-             bf = self[name]

```
[W] `u09` django/forms/forms.py (line 389)
```
-         for name, field in self.fields.items():

-             if field.disabled:

-                 value = self.get_initial_for_field(field, name)

-             else:

-                 value = self._field_data_value(field, self.add_prefix(name))

  ... (3 more lines)
```
`u10` django/forms/forms.py (line 396)
```
-                     initial = self.get_initial_for_field(field, name)

-                     value = field.clean(value, initial)

+                     value = field.clean(value, bf.initial)

```
`u11` django/forms/forms.py (line 438)
```
-         data = []

-         for name, field in self.fields.items():

-             data_value = self._field_data_value(field, self.add_prefix(name))

-             if not field.show_hidden_initial:

-                 # Use the BoundField's initial as this is the value passed to

  ... (17 more lines)
```
(other omitted units, not shown: u01 django/forms/boundfield.py; u02 django/forms/boundfield.py; u03 django/forms/boundfield.py)

## Item 79  (django__django-14631)

**Issue:** BaseForm's _clean_fields() and changed_data should access values via BoundField Description (last modified by Chris Jerdonek) While working on #32917, I noticed that ​BaseForm._clean_fields() and ​BaseForm.changed_data don't currently access their values through a BoundField object. It would be better for consistency if they did, and to reduce the number of code paths. One consequence of the current code is that form._clean_fields() can return a different value from form[name].initial when they should be the same. This case is almost, but not quite, covered by ​test_datetime_clean_initial_callable_disabled() (the test can be adjusted to cover this case). As part of this ticket and in line with accessing data through the BoundField objects, I noticed that the code would also be simpler if the per-field logic of changed_data() were moved into a method of the BoundField class. It could be c

>>> `u01` django/forms/boundfield.py (line 3)
```
+ from django.core.exceptions import ValidationError

```
`u02` django/forms/boundfield.py (line 234)
```
+     def has_changed(self):

+         field = self.field

+         if field.disabled:

+             return False

+         data_value = self.data

  ... (14 more lines)
```
[W] `u03` django/forms/forms.py (line 390)
```
+             bf = self[name]

```
[W] `u04` django/forms/forms.py (line 391)
```
-                 value = self.get_initial_for_field(field, name)

+                 value = bf.initial

```
(other omitted units, not shown: u05 django/forms/forms.py; u06 django/forms/forms.py; u07 django/forms/forms.py)

## Item 80  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u03` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u04` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u09` sympy/core/numbers.py (line 699)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u10` sympy/core/numbers.py (line 707)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u11` sympy/core/numbers.py (line 715)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u12` sympy/core/numbers.py (line 722)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u14` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u15` sympy/core/numbers.py (line 1284)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u16` sympy/core/numbers.py (line 1298)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u17` sympy/core/numbers.py (line 1312)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u18` sympy/core/numbers.py (line 1326)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u19` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u20` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u21` sympy/core/numbers.py (line 1742)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u22` sympy/core/numbers.py (line 1760)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u23` sympy/core/numbers.py (line 1778)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u24` sympy/core/numbers.py (line 1796)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u25` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u26` sympy/core/numbers.py (line 2120)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u27` sympy/core/numbers.py (line 2129)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u28` sympy/core/numbers.py (line 2138)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u29` sympy/core/numbers.py (line 2147)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
>>> `u30` sympy/core/numbers.py (line 2842)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u31` sympy/core/numbers.py (line 2851)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u32` sympy/core/numbers.py (line 2865)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u33` sympy/core/numbers.py (line 2879)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u34` sympy/core/numbers.py (line 3063)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u35` sympy/core/numbers.py (line 3077)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u36` sympy/core/numbers.py (line 3086)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u37` sympy/core/numbers.py (line 3095)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u38` sympy/core/numbers.py (line 3341)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u39` sympy/core/numbers.py (line 3350)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u40` sympy/core/numbers.py (line 3356)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u41` sympy/core/numbers.py (line 3377)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u42` sympy/core/numbers.py (line 3390)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u43` sympy/core/numbers.py (line 3401)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u05 sympy/core/expr.py; u06 sympy/core/expr.py; u07 sympy/core/expr.py; u08 sympy/core/expr.py; u44 sympy/plotting/plot.py; u45 sympy/sets/sets.py; u46 sympy/sets/sets.py; u47 sympy/sets/sets.py; u48 sympy/sets/sets.py)

## Item 81  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

`u01` sympy/combinatorics/permutations.py (line 168)
```
+ 

```
`u02` sympy/combinatorics/permutations.py (line 212)
```
+ 

```
`u03` sympy/combinatorics/permutations.py (line 463)
```
+ 

```
[W] `u04` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u05` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u06` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

+             if isinstance(a, cls):  # g

```
[W] `u07` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
`u08` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u09` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
`u10` sympy/combinatorics/permutations.py (line 880)
```
- 

```
`u11` sympy/combinatorics/permutations.py (line 920)
```
-         size = len(aform)

-         obj = Basic.__new__(cls, aform)

-         obj._array_form = aform

-         obj._size = size

-         return obj

```
[W] `u12` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+         return cls._af_new(aform)

+ 

+     @classmethod

  ... (1 more lines)
```
[W] `u13` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u14` sympy/combinatorics/permutations.py (line 1161)
```
-         rv = Perm.unrank_lex(self.size, rank)

+         rv = self.unrank_lex(self.size, rank)

```
`u15` sympy/combinatorics/permutations.py (line 1221)
```
-     @staticmethod

-     def rmul_with_af(*args):

+     @classmethod

+     def rmul_with_af(cls, *args):

```
`u16` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

+         rv = cls._af_new(_af_rmuln(*a))

```
`u17` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         return self._af_new(_af_rmul(a, b))

```
`u18` sympy/combinatorics/permutations.py (line 1240)
```
-         """This is needed to coerse other to Permutation in rmul."""

-         return Perm(other)*self

+         """This is needed to coerce other to Permutation in rmul."""

+         cls = type(self)

+         return cls(other)*self

```
[W] `u19` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
`u20` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u22` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
[W] `u23` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u24` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u25` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return self._af_new(id_perm)

```
`u26` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return self.unrank_nonlex(self.size, r + 1)

```
[W] `u27` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u28` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u29` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u30` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u31` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
>>> `u32` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls(perm)

```
[W] `u33` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u34` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u35` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u36` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u37` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
`u38` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 82  (django__django-15128)

**Issue:** Query.change_aliases raises an AssertionError Description Python Version: 3.9.2 Django Version: 2.2.24, 3.2.9 (reproduced using two different versions) Code to Reproduce # models.py from django.db import models class Foo(models.Model): qux = models.ForeignKey("app.Qux", on_delete=models.CASCADE, related_name="foos") class Bar(models.Model): foo = models.ForeignKey("app.Foo", on_delete=models.CASCADE, related_name="bars") another_foo = models.ForeignKey("app.Foo", on_delete=models.CASCADE, related_name="other_bars") baz = models.ForeignKey("app.Baz", on_delete=models.CASCADE, related_name="bars") class Baz(models.Model): pass class Qux(models.Model): bazes = models.ManyToManyField("app.Baz", related_name="quxes") # Failing tests from django.db.models import Q from bug.app.models import Foo, Qux qux = Qux.objects.create() qs1 = qux.foos.all() qs2 = Foo.objects.filter( Q(bars__baz__in=qux.b

[W] `u01` django/db/models/sql/query.py (line 574)
```
+         # If lhs and rhs shares the same alias prefix, it is possible to have

+         # conflicting alias changes like T4 -> T5, T5 -> T6, which might end up

+         # as T4 -> T6 while combining two querysets. To prevent this, change an

+         # alias prefix of the rhs and update current aliases accordingly,

+         # except if the alias is the base table since it must be present in the

  ... (4 more lines)
```
`u02` django/db/models/sql/query.py (line 591)
```
-         # Base table must be present in the query - this is the same

-         # table on both sides.

-         self.get_initial_alias()

```
`u03` django/db/models/sql/query.py (line 848)
```
+         # If keys and values of change_map were to intersect, an alias might be

+         # updated twice (e.g. T4 -> T5, T5 -> T6, so also T4 -> T6) depending

+         # on their order in change_map.

```
[W] `u04` django/db/models/sql/query.py (line 881)
```
-     def bump_prefix(self, outer_query):

+     def bump_prefix(self, other_query, exclude=None):

```
`u05` django/db/models/sql/query.py (line 884)
```
-         that the outer query's aliases and this query's aliases will not

+         that the other query's aliases and this query's aliases will not

```
>>> `u06` django/db/models/sql/query.py (line 886)
```
-         after this call.

+         after this call. To prevent changing aliases use the exclude parameter.

```
[W] `u07` django/db/models/sql/query.py (line 906)
```
-         if self.alias_prefix != outer_query.alias_prefix:

+         if self.alias_prefix != other_query.alias_prefix:

```
[W] `u08` django/db/models/sql/query.py (line 924)
```
-         outer_query.subq_aliases = outer_query.subq_aliases.union(self.subq_aliases)

+         other_query.subq_aliases = other_query.subq_aliases.union(self.subq_aliases)

+         if exclude is None:

+             exclude = {}

```
[W] `u09` django/db/models/sql/query.py (line 928)
```
+             if alias not in exclude

```

## Item 83  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

`u01` sympy/combinatorics/permutations.py (line 168)
```
+ 

```
`u02` sympy/combinatorics/permutations.py (line 212)
```
+ 

```
`u03` sympy/combinatorics/permutations.py (line 463)
```
+ 

```
[W] `u04` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u05` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u06` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

+             if isinstance(a, cls):  # g

```
[W] `u07` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
`u08` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u09` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
`u10` sympy/combinatorics/permutations.py (line 880)
```
- 

```
`u11` sympy/combinatorics/permutations.py (line 920)
```
-         size = len(aform)

-         obj = Basic.__new__(cls, aform)

-         obj._array_form = aform

-         obj._size = size

-         return obj

```
[W] `u12` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+         return cls._af_new(aform)

+ 

+     @classmethod

  ... (1 more lines)
```
[W] `u13` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u14` sympy/combinatorics/permutations.py (line 1161)
```
-         rv = Perm.unrank_lex(self.size, rank)

+         rv = self.unrank_lex(self.size, rank)

```
`u15` sympy/combinatorics/permutations.py (line 1221)
```
-     @staticmethod

-     def rmul_with_af(*args):

+     @classmethod

+     def rmul_with_af(cls, *args):

```
`u16` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

+         rv = cls._af_new(_af_rmuln(*a))

```
>>> `u17` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         return self._af_new(_af_rmul(a, b))

```
`u18` sympy/combinatorics/permutations.py (line 1240)
```
-         """This is needed to coerse other to Permutation in rmul."""

-         return Perm(other)*self

+         """This is needed to coerce other to Permutation in rmul."""

+         cls = type(self)

+         return cls(other)*self

```
[W] `u19` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
`u20` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u22` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
[W] `u23` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u24` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u25` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return self._af_new(id_perm)

```
`u26` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return self.unrank_nonlex(self.size, r + 1)

```
[W] `u27` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u28` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u29` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u30` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u31` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
`u32` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls(perm)

```
[W] `u33` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u34` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u35` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u36` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u37` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
`u38` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 84  (django__django-16032)

**Issue:** __in doesn't clear selected fields on the RHS when QuerySet.alias() is used after annotate(). Description Here is a test case to reproduce the bug, you can add this in tests/annotations/tests.py def test_annotation_and_alias_filter_in_subquery(self): long_books_qs = ( Book.objects.filter( pages__gt=400, ) .annotate(book_annotate=Value(1)) .alias(book_alias=Value(1)) ) publisher_books_qs = ( Publisher.objects.filter( book__in=long_books_qs ) .values("name") ) self.assertCountEqual( publisher_books_qs, [ {'name': 'Apress'}, {'name': 'Sams'}, {'name': 'Prentice Hall'}, {'name': 'Morgan Kaufmann'} ] ) You should get this error: django.db.utils.OperationalError: sub-select returns 10 columns - expected 1

>>> `u01` django/db/models/sql/query.py (line 267)
```
+         # `annotation_select_mask` is used to control which annotations appear

+         # in the SELECT clause. It may be set even when the query is still

+         # selecting the model's default columns (e.g. when adding an

+         # unselected alias() after annotate()). In that case, the query doesn't

+         # have explicit select fields and can still be safely reduced to a

+         # single primary key column when used as a subquery for lookups such as

+         # `__in`.

```
[W] `u02` django/db/models/sql/query.py (line 268)
```
-             self.select or self.annotation_select_mask or self.extra_select_mask

+             self.select

+             or self.extra_select_mask

+             or (self.annotation_select_mask and not self.default_cols)

```

## Item 85  (django__django-15731)

**Issue:** inspect.signature() returns incorrect signature on manager methods. Description (last modified by Shiva Kumar) inspect.signature returns incorrect signature information when used on queryset methods import inspect from django.db import models class Person(models.Model): name = models.CharField(max_length=100) print(inspect.signature(Person.objects.bulk_create)) # actual: (*args, **kwargs) # expected: (objs, batch_size=None, ignore_conflicts=False) ipython and jupyter seem to internally use inspect.signature to show documentation when using the <obj>? command and they too show incorrect signature information: The issue is due to the code at ​https://github.com/django/django/blob/fe2e1478464846638082219c933a4302e5cf3037/django/db/models/manager.py#L84 Although we are ensuring the decorated method has the right name and docstring on lines 87 and 88, complete metadata is not copied. The fix 

[W] `u01` django/db/models/manager.py (line 1)
```
+ import functools

```
[W] `u02` django/db/models/manager.py (line 83)
```
+             @functools.wraps(method)

```
>>> `u03` django/db/models/manager.py (line 86)
```
-             manager_method.__name__ = method.__name__

-             manager_method.__doc__ = method.__doc__

```

## Item 86  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u06` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u07` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u12` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u18` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         return not self == other

```
`u35` sympy/polys/polyclasses.py (line 1002)
```
-         return not f.__eq__(g)

+         return not f == g

```
`u36` sympy/polys/polyclasses.py (line 1006)
```
-             return f.__eq__(g)

+             return f == g

```
`u37` sympy/polys/polyclasses.py (line 1020)
```
-         return F.__lt__(G)

+         return F < G

```
`u38` sympy/polys/polyclasses.py (line 1024)
```
-         return F.__le__(G)

+         return F <= G

```
`u39` sympy/polys/polyclasses.py (line 1028)
```
-         return F.__gt__(G)

+         return F > G

```
`u40` sympy/polys/polyclasses.py (line 1032)
```
-         return F.__ge__(G)

+         return F >= G

```
`u41` sympy/polys/polyclasses.py (line 1467)
```
-         return F.__lt__(G)

+         return F < G

```
>>> `u42` sympy/polys/polyclasses.py (line 1471)
```
-         return F.__le__(G)

+         return F <= G

```
`u43` sympy/polys/polyclasses.py (line 1475)
```
-         return F.__gt__(G)

+         return F > G

```
`u44` sympy/polys/polyclasses.py (line 1479)
```
-         return F.__ge__(G)

+         return F >= G

```
`u45` sympy/polys/polyclasses.py (line 1732)
```
-         return F.__lt__(G)

+         return F < G

```
`u46` sympy/polys/polyclasses.py (line 1736)
```
-         return F.__le__(G)

+         return F <= G

```
`u47` sympy/polys/polyclasses.py (line 1740)
```
-         return F.__gt__(G)

+         return F > G

```
`u48` sympy/polys/polyclasses.py (line 1744)
```
-         return F.__ge__(G)

+         return F >= G

```
(other omitted units, not shown: u03 sympy/core/basic.py; u04 sympy/core/exprtools.py; u05 sympy/core/exprtools.py; u08 sympy/core/numbers.py; u09 sympy/core/numbers.py; u10 sympy/core/numbers.py; u11 sympy/core/numbers.py; u14 sympy/core/numbers.py; u15 sympy/core/numbers.py; u16 sympy/core/numbers.py; u17 sympy/core/numbers.py; u19 sympy/core/numbers.py; u20 sympy/core/numbers.py; u21 sympy/geometry/entity.py; u22 sympy/physics/optics/medium.py; u23 sympy/physics/optics/medium.py; u24 sympy/physics/vector/dyadic.py; u25 sympy/physics/vector/frame.py; u26 sympy/physics/vector/vector.py; u27 sympy/polys/agca/modules.py; u28 s)

## Item 87  (django__django-11603)

**Issue:** Add DISTINCT support for Avg and Sum aggregates. Description As an extension of #28658, aggregates should be supported for other general aggregates such as Avg and Sum. Before 2.2, these aggregations just ignored the parameter, but now throw an exception. This change would just involve setting these classes as allowing DISTINCT, and could also be applied to Min and Max (although pointless).

[W] `u01` django/db/models/aggregates.py (line 101)
```
+     allow_distinct = True

```
>>> `u02` django/db/models/aggregates.py (line 123)
```
+     allow_distinct = True

```
`u03` django/db/models/aggregates.py (line 128)
```
+     allow_distinct = True

```
[W] `u04` django/db/models/aggregates.py (line 144)
```
+     allow_distinct = True

```

## Item 88  (sympy__sympy-20801)

**Issue:** S(0.0) == S.false returns True This issue is related to those listed in #20033. As shown by @sayandip18, comparing `S.false` to `S(0.0)` returns 2 different results depending on the order in which they are compared: ```pycon >>> from sympy import * >>> S(0.0) == S.false True >>> S.false == S(0.0) False ``` Based on the results of comparison to `S(0)`: ```pycon >>> S(0) == S.false False >>> S.false == S(0) False ``` I assume we would want `S(0.0) == S.false` to return True as well?

`u01` sympy/core/numbers.py (line 1384)
```
+         # Handle Python bool before sympification

+         if isinstance(other, bool):

+             other = int(other)

```
[W] `u02` sympy/core/numbers.py (line 1388)
```
-         if not self:

-             return not other

```
>>> `u03` sympy/core/numbers.py (line 1392)
```
+         if not self:

+             return not other

```
`u04` sympy/core/numbers.py (line 1411)
```
- 

```

## Item 89  (django__django-11603)

**Issue:** Add DISTINCT support for Avg and Sum aggregates. Description As an extension of #28658, aggregates should be supported for other general aggregates such as Avg and Sum. Before 2.2, these aggregations just ignored the parameter, but now throw an exception. This change would just involve setting these classes as allowing DISTINCT, and could also be applied to Min and Max (although pointless).

[W] `u01` django/db/models/aggregates.py (line 101)
```
+     allow_distinct = True

```
`u02` django/db/models/aggregates.py (line 123)
```
+     allow_distinct = True

```
`u03` django/db/models/aggregates.py (line 128)
```
+     allow_distinct = True

```
`u04` django/db/models/aggregates.py (line 132)
```
+     allow_distinct = True

```
[W] `u05` django/db/models/aggregates.py (line 144)
```
+     allow_distinct = True

```
>>> `u06` django/db/models/aggregates.py (line 148)
```
+     allow_distinct = True

```

## Item 90  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented    # sympy != other

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u07` sympy/core/numbers.py (line 699)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u08` sympy/core/numbers.py (line 707)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u09` sympy/core/numbers.py (line 715)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u10` sympy/core/numbers.py (line 722)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
[W] `u11` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
[W] `u12` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u13` sympy/core/numbers.py (line 1284)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u14` sympy/core/numbers.py (line 1298)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u15` sympy/core/numbers.py (line 1312)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u16` sympy/core/numbers.py (line 1326)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u17` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
[W] `u18` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u19` sympy/core/numbers.py (line 1742)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u20` sympy/core/numbers.py (line 1760)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u21` sympy/core/numbers.py (line 1778)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u22` sympy/core/numbers.py (line 1796)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u23` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u24` sympy/core/numbers.py (line 2120)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u25` sympy/core/numbers.py (line 2129)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u26` sympy/core/numbers.py (line 2138)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u27` sympy/core/numbers.py (line 2147)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u28` sympy/core/numbers.py (line 2833)
```
-         return other is S.Infinity

+         return (other is S.Infinity) if isinstance(other, Expr) else NotImplemented

```
`u29` sympy/core/numbers.py (line 2836)
```
-         return other is not S.Infinity

+         return (other is not S.Infinity) if isinstance(other, Expr) else NotImplemented

```
`u30` sympy/core/numbers.py (line 2842)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u31` sympy/core/numbers.py (line 2851)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u32` sympy/core/numbers.py (line 2865)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u33` sympy/core/numbers.py (line 2879)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u34` sympy/core/numbers.py (line 3054)
```
-         return other is S.NegativeInfinity

+         return (other is S.NegativeInfinity) if isinstance(other, Expr) else NotImplemented

```
`u35` sympy/core/numbers.py (line 3057)
```
-         return other is not S.NegativeInfinity

+         return (other is not S.NegativeInfinity) if isinstance(other, Expr) else NotImplemented

```
`u36` sympy/core/numbers.py (line 3063)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u37` sympy/core/numbers.py (line 3077)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u38` sympy/core/numbers.py (line 3086)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
>>> `u39` sympy/core/numbers.py (line 3095)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u40` sympy/core/numbers.py (line 3220)
```
-         return other is S.NaN

+         return (other is S.NaN) if isinstance(other, Expr) else NotImplemented

```
`u41` sympy/core/numbers.py (line 3223)
```
-         return other is not S.NaN

+         return (other is not S.NaN) if isinstance(other, Expr) else NotImplemented

```
`u42` sympy/core/numbers.py (line 3341)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
`u43` sympy/core/numbers.py (line 3350)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u44` sympy/core/numbers.py (line 3356)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u45` sympy/core/numbers.py (line 3377)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u46` sympy/core/numbers.py (line 3390)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u47` sympy/core/numbers.py (line 3401)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
(other omitted units, not shown: u03 sympy/core/expr.py; u04 sympy/core/expr.py; u05 sympy/core/expr.py; u06 sympy/core/expr.py)

## Item 91  (django__django-13344)

**Issue:** Coroutine passed to the first middleware's process_response() instead of HttpResponse. Description Like the title says, using ASGI (+ uvicorn in my case), the first middleware (according to the list in settings.py) receives a coroutine as its response parameter, while all other middlewares down the line receive a django.http.response.HttpResponse object. This seems to have caused an issue in the django-cors-headers package which is often placed first in order: ​https://github.com/adamchainz/django-cors-headers/issues/558 How to reproduce: Set up a django 3.1 project with an async server (uvicorn in my case) Create a dummy class-based middleware that prints the types of arguments it receives in its process_response method: class DummyMiddleware(MiddlewareMixin): def process_response(self, request, response): print(request.__class__, response.__class__) Set up the middleware as the first o

[W] `u02` django/middleware/cache.py (line 66)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
`u03` django/middleware/cache.py (line 72)
```
-         self.get_response = get_response

```
[W] `u04` django/middleware/cache.py (line 130)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
`u05` django/middleware/cache.py (line 134)
```
-         self.get_response = get_response

```
[W] `u06` django/middleware/cache.py (line 175)
```
-         self._get_response_none_deprecation(get_response)

-         self.get_response = get_response

+         super().__init__(get_response)

```
`u07` django/middleware/cache.py (line 186)
```
+             self.key_prefix = key_prefix

```
`u08` django/middleware/cache.py (line 187)
```
-             key_prefix = settings.CACHE_MIDDLEWARE_KEY_PREFIX

-         self.key_prefix = key_prefix

- 

+             pass

```
`u09` django/middleware/cache.py (line 194)
```
+             self.cache_alias = cache_alias

+             self.cache = caches[self.cache_alias]

```
`u10` django/middleware/cache.py (line 195)
```
-             cache_alias = settings.CACHE_MIDDLEWARE_ALIAS

-         self.cache_alias = cache_alias

+             pass

```
>>> `u11` django/middleware/cache.py (line 198)
```
-         if cache_timeout is None:

-             cache_timeout = settings.CACHE_MIDDLEWARE_SECONDS

-         self.cache_timeout = cache_timeout

+         if cache_timeout is not None:

+             self.cache_timeout = cache_timeout

```
`u12` django/middleware/cache.py (line 202)
```
-         self.cache = caches[self.cache_alias]

```
[W] `u13` django/middleware/security.py (line 11)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
(other omitted units, not shown: u01 django/contrib/sessions/middleware.py; u14 django/middleware/security.py)

## Item 92  (django__django-10973)

**Issue:** Use subprocess.run and PGPASSWORD for client in postgres backend Description ​subprocess.run was added in python 3.5 (which is the minimum version since Django 2.1). This function allows you to pass a custom environment for the subprocess. Using this in django.db.backends.postgres.client to set PGPASSWORD simplifies the code and makes it more reliable.

`u01` django/db/backends/postgresql/client.py (line 4)
```
- from django.core.files.temp import NamedTemporaryFile

```
>>> `u02` django/db/backends/postgresql/client.py (line 8)
```
- def _escape_pgpass(txt):

-     """

-     Escape a fragment of a PostgreSQL .pgpass file.

-     """

-     return txt.replace('\\', '\\\\').replace(':', '\\:')

- 

- 

```
`u03` django/db/backends/postgresql/client.py (line 36)
```
-         temp_pgpass = None

```
[W] `u04` django/db/backends/postgresql/client.py (line 38)
```
+         subprocess_env = os.environ.copy()

+         if passwd:

+             subprocess_env['PGPASSWORD'] = str(passwd)

```
`u05` django/db/backends/postgresql/client.py (line 39)
```
-             if passwd:

-                 # Create temporary .pgpass file.

-                 temp_pgpass = NamedTemporaryFile(mode='w+')

-                 try:

-                     print(

  ... (14 more lines)
```
[W] `u06` django/db/backends/postgresql/client.py (line 60)
```
-             subprocess.check_call(args)

+             subprocess.run(args, check=True, env=subprocess_env)

```
`u07` django/db/backends/postgresql/client.py (line 64)
```
-             if temp_pgpass:

-                 temp_pgpass.close()

-                 if 'PGPASSFILE' in os.environ:  # unit tests need cleanup

-                     del os.environ['PGPASSFILE']

```

## Item 93  (django__django-14007)

**Issue:** Database converters (from_db_value) not called for returning_fields on insert Description Making a subclass of BigAutoField, I've found that, unlike all other query pathways, on insert the returned integer is not passed through any database converters defined for the field - including the from_db_value hook. This means that a field which would normally use a wrapper class has instead a plain integer. Take this field: class MyAutoField(models.BigAutoField): def from_db_value(self, value, expression, connection): if value is None: return None return MyIntWrapper(value) def get_prep_value(self, value): if value is None: return None return int(value) And a model that uses it: class AutoModel(models.Model): id = MyAutoField(primary_key=True) Queried instances have the wrapper class for id: >>> am = AutoModel.objects.first() >>> am.id <MyIntWrapper: 1> But on creation, the returned integer is 

[W] `u01` django/db/models/base.py (line 874)
```
+                     if value is not None:

+                         converters = field.get_db_converters(connections[using])

+                         for converter in converters:

+                             value = converter(value, None, connections[using])

```
>>> `u02` django/db/models/query.py (line 507)
```
+                             if result is not None:

+                                 converters = field.get_db_converters(connection)

+                                 for converter in converters:

+                                     result = converter(result, None, connection)

```
`u03` django/db/models/query.py (line 520)
```
+                         if result is not None:

+                             converters = field.get_db_converters(connection)

+                             for converter in converters:

+                                 result = converter(result, None, connection)

```

## Item 94  (django__django-15973)

**Issue:** Defining the "through" model in a many-to-many field in another app causes "AttributeError: 'str' object has no attribute '_meta'" on migration Description I tried migrating my apps into the database, the three relevant apps are called: "fonte", "fonte_variavel" and "variavel". fonte and variavel models have a many-to-many relationship (field being defined on "fonte"). The many-to-many field uses fonte_variavel model as the "through" argument. Below are the models when I define them on separate apps. # core/fonte/models.py class FonteModel(Model): nome = TextField(unique=True) descricao = TextField() data_inicial = DateField() data_final = DateField(blank=True, null=True) variaveis = ManyToManyField("variavel.VariavelModel", through="fonte_variavel.FonteVariavelModel") def __str__(self): return self.nome class Meta: db_table = "fontes" verbose_name = "Fonte" verbose_name_plural = "Fontes

`u01` django/db/backends/base/schema.py (line 452)
```
-             if field.remote_field.through._meta.auto_created:

-                 self.create_model(field.remote_field.through)

+             if self._resolve_through_model(field, model)._meta.auto_created:

+                 self.create_model(self._resolve_through_model(field, model))

```
`u02` django/db/backends/base/schema.py (line 459)
```
-             if field.remote_field.through._meta.auto_created:

-                 self.delete_model(field.remote_field.through)

+             if self._resolve_through_model(field, model)._meta.auto_created:

+                 self.delete_model(self._resolve_through_model(field, model))

```
`u03` django/db/backends/base/schema.py (line 632)
```
-         if field.many_to_many and field.remote_field.through._meta.auto_created:

-             return self.create_model(field.remote_field.through)

+         if field.many_to_many and self._resolve_through_model(field, model)._meta.auto_created:

+             return self.create_model(self._resolve_through_model(field, model))

```
>>> `u04` django/db/backends/base/schema.py (line 706)
```
-         if field.many_to_many and field.remote_field.through._meta.auto_created:

-             return self.delete_model(field.remote_field.through)

+         if field.many_to_many and self._resolve_through_model(field, model)._meta.auto_created:

+             return self.delete_model(self._resolve_through_model(field, model))

```
`u05` django/db/backends/base/schema.py (line 759)
```
-                 old_field.remote_field.through

-                 and new_field.remote_field.through

-                 and old_field.remote_field.through._meta.auto_created

-                 and new_field.remote_field.through._meta.auto_created

+                 self._resolve_through_model(old_field, model)

  ... (3 more lines)
```
`u06` django/db/backends/base/schema.py (line 770)
```
-                 old_field.remote_field.through

-                 and new_field.remote_field.through

-                 and not old_field.remote_field.through._meta.auto_created

-                 and not new_field.remote_field.through._meta.auto_created

+                 self._resolve_through_model(old_field, model)

  ... (3 more lines)
```
`u07` django/db/backends/base/schema.py (line 1250)
```
-             old_field.remote_field.through._meta.db_table

-             != new_field.remote_field.through._meta.db_table

+             self._resolve_through_model(old_field, model)._meta.db_table

+             != self._resolve_through_model(new_field, model)._meta.db_table

```
`u08` django/db/backends/base/schema.py (line 1254)
```
-                 old_field.remote_field.through,

-                 old_field.remote_field.through._meta.db_table,

-                 new_field.remote_field.through._meta.db_table,

+                 self._resolve_through_model(old_field, model),

+                 self._resolve_through_model(old_field, model)._meta.db_table,

  ... (1 more lines)
```
`u09` django/db/backends/base/schema.py (line 1260)
```
-             new_field.remote_field.through,

+             self._resolve_through_model(new_field, model),

```
`u10` django/db/backends/base/schema.py (line 1264)
```
-             old_field.remote_field.through._meta.get_field(

+             self._resolve_through_model(old_field, model)._meta.get_field(

```
`u11` django/db/backends/base/schema.py (line 1267)
```
-             new_field.remote_field.through._meta.get_field(

+             self._resolve_through_model(new_field, model)._meta.get_field(

```
`u12` django/db/backends/base/schema.py (line 1272)
```
-             new_field.remote_field.through,

+             self._resolve_through_model(new_field, model),

```
`u13` django/db/backends/base/schema.py (line 1274)
```
-             old_field.remote_field.through._meta.get_field(old_field.m2m_field_name()),

-             new_field.remote_field.through._meta.get_field(new_field.m2m_field_name()),

+             self._resolve_through_model(old_field, model)._meta.get_field(old_field.m2m_field_name()),

+             self._resolve_through_model(new_field, model)._meta.get_field(new_field.m2m_field_name()),

```
`u14` django/db/backends/base/schema.py (line 1754)
```
+ 

+     def _resolve_through_model(self, field, model):

+         """

+         Return the through model instance, resolving string references.

+         """

  ... (5 more lines)
```
[W] `u15` django/db/migrations/autodetector.py (line 1424)
```
-                 remote_field_model,

+                 field.remote_field.through,

```

## Item 95  (django__django-14631)

**Issue:** BaseForm's _clean_fields() and changed_data should access values via BoundField Description (last modified by Chris Jerdonek) While working on #32917, I noticed that ​BaseForm._clean_fields() and ​BaseForm.changed_data don't currently access their values through a BoundField object. It would be better for consistency if they did, and to reduce the number of code paths. One consequence of the current code is that form._clean_fields() can return a different value from form[name].initial when they should be the same. This case is almost, but not quite, covered by ​test_datetime_clean_initial_callable_disabled() (the test can be adjusted to cover this case). As part of this ticket and in line with accessing data through the BoundField objects, I noticed that the code would also be simpler if the per-field logic of changed_data() were moved into a method of the BoundField class. It could be c

[W] `u04` django/forms/forms.py (line 145)
```
+     def _bound_items(self):

+         """Yield (name, bf) pairs, where bf is a BoundField object."""

+         for name in self.fields:

+             yield name, self[name]

+ 

```
`u05` django/forms/forms.py (line 146)
```
+         """Yield the form's fields as BoundField objects."""

```
`u06` django/forms/forms.py (line 199)
```
-     def _field_data_value(self, field, html_name):

-         return self._widget_data_value(field.widget, html_name)

- 

```
>>> `u07` django/forms/forms.py (line 208)
```
-         for name, field in self.fields.items():

+         for name, bf in self._bound_items():

+             field = bf.field

```
`u08` django/forms/forms.py (line 210)
```
-             bf = self[name]

```
[W] `u09` django/forms/forms.py (line 389)
```
-         for name, field in self.fields.items():

-             if field.disabled:

-                 value = self.get_initial_for_field(field, name)

-             else:

-                 value = self._field_data_value(field, self.add_prefix(name))

  ... (3 more lines)
```
`u10` django/forms/forms.py (line 396)
```
-                     initial = self.get_initial_for_field(field, name)

-                     value = field.clean(value, initial)

+                     value = field.clean(value, bf.initial)

```
`u11` django/forms/forms.py (line 438)
```
-         data = []

-         for name, field in self.fields.items():

-             data_value = self._field_data_value(field, self.add_prefix(name))

-             if not field.show_hidden_initial:

-                 # Use the BoundField's initial as this is the value passed to

  ... (17 more lines)
```
(other omitted units, not shown: u01 django/forms/boundfield.py; u02 django/forms/boundfield.py; u03 django/forms/boundfield.py)

## Item 96  (sympy__sympy-12419)

**Issue:** Sum of the elements of an identity matrix is zero I think this is a bug. I created a matrix by M.T * M under an assumption that M is orthogonal. SymPy successfully recognized that the result is an identity matrix. I tested its identity-ness by element-wise, queries, and sum of the diagonal elements and received expected results. However, when I attempt to evaluate the total sum of the elements the result was 0 while 'n' is expected. ``` from sympy import * from sympy import Q as Query n = Symbol('n', integer=True, positive=True) i, j = symbols('i j', integer=True) M = MatrixSymbol('M', n, n) e = None with assuming(Query.orthogonal(M)): e = refine((M.T * M).doit()) # Correct: M.T * M is an identity matrix. print(e, e[0, 0], e[0, 1], e[1, 0], e[1, 1]) # Correct: The output is True True print(ask(Query.diagonal(e)), ask(Query.integer_elements(e))) # Correct: The sum of the diagonal elements

[W] `u03` sympy/matrices/expressions/matexpr.py (line 2)
```
+ from sympy.functions.special.tensor_functions import KroneckerDelta

```
[W] `u04` sympy/matrices/expressions/matexpr.py (line 480)
```
-         else:

-             return S.Zero

+         return KroneckerDelta(i, j)

```
`u13` sympy/tensor/array/ndim_array.py (line 102)
```
-         if isinstance(value, (collections.Iterable, MatrixBase, NDimArray)):

+         if isinstance(value, (collections.abc.Iterable, MatrixBase, NDimArray)):

```
`u14` sympy/tensor/array/ndim_array.py (line 108)
```
-             if not isinstance(pointer, collections.Iterable):

+             if not isinstance(pointer, collections.abc.Iterable):

```
`u15` sympy/tensor/array/ndim_array.py (line 133)
```
-         elif shape is None and isinstance(iterable, collections.Iterable):

+         elif shape is None and isinstance(iterable, collections.abc.Iterable):

```
`u16` sympy/tensor/array/ndim_array.py (line 311)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
`u17` sympy/tensor/array/ndim_array.py (line 320)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
>>> `u18` sympy/tensor/array/ndim_array.py (line 329)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u05 sympy/matrices/matrices.py; u06 sympy/matrices/sparse.py; u07 sympy/matrices/tests/test_matrices.py; u08 sympy/physics/mechanics/linearize.py; u09 sympy/plotting/plot.py; u10 sympy/printing/conventions.py; u11 sympy/tensor/array/arrayop.py; u12 sympy/tensor/array/arrayop.py; u19 sympy/tensor/indexed.py)

## Item 97  (django__django-13512)

**Issue:** Admin doesn't display properly unicode chars in JSONFields. Description (last modified by ZhaoQi99) >>> import json >>> print json.dumps('中国') "\u4e2d\u56fd" json.dumps use ASCII encoding by default when serializing Chinese. So when we edit a JsonField which contains Chinese character in Django admin,it will appear in ASCII characters. I have try to fix this this problem in ​https://github.com/adamchainz/django-mysql/pull/714.And it works prefectly.

[W] `u01` django/contrib/admin/utils.py (line 1)
```
+ import json

```
[W] `u02` django/contrib/admin/utils.py (line 402)
```
-             return field.get_prep_value(value)

+             # Use json.dumps to render JSONField values for display so that

+             # non-ASCII characters are preserved (ensure_ascii=False).

+             # Use the field's encoder if provided.

+             encoder = getattr(field, 'encoder', None)

  ... (1 more lines)
```
>>> `u03` django/contrib/postgres/forms/hstore.py (line 21)
```
-             return json.dumps(value)

+             # Preserve non-ASCII characters when serializing for display

+             return json.dumps(value, ensure_ascii=False)

```
[W] `u04` django/forms/fields.py (line 1260)
```
-         return json.dumps(value, cls=self.encoder)

+         # Preserve non-ASCII characters when serializing for display.

+         # The encoder may be None; json.dumps handles cls=None.

+         return json.dumps(value, cls=self.encoder, ensure_ascii=False)

```

## Item 98  (sympy__sympy-13878)

**Issue:** Precompute the CDF of several distributions where integration doesn't work well The way [continuous distributions](http://docs.sympy.org/dev/modules/stats.html#continuous-types) are implemented is that the density function (PDF) is defined, and then the cumulative distribution function (CDF) is meant to be obtained by integration. This often doesn't work well because integration is hard. In such cases we should have an internal `_cdf` method with a precomputed CDF, as is the case for Normal and Uniform presently. Below I list the distributions for which `cdf` does not perform well, with specific examples that can be used as tests after the `_cdf` methods are added. I don't put in some insane edge cases; these are pretty simple inputs. The documentation linked above has Wikipedia references, where the formulas for CDF can be found. A way to test precomputed CDF automatically is to differe

`u01` sympy/stats/crv_types.py (line 49)
```
-                    Lambda, Basic, lowergamma, erf, erfc, I)

+                    Lambda, Basic, lowergamma, erf, erfc, I, uppergamma, hyper)

```
`u02` sympy/stats/crv_types.py (line 135)
```
+ 

```
[W] `u03` sympy/stats/crv_types.py (line 155)
```
+     def _cdf(self, x):

+         from sympy import asin

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < a),

  ... (4 more lines)
```
>>> `u04` sympy/stats/crv_types.py (line 180)
```
-     >>> from sympy.stats import Arcsin, density

+     >>> from sympy.stats import Arcsin, density, cdf

```
`u05` sympy/stats/crv_types.py (line 192)
```
+     >>> cdf(X)(z)

+     Piecewise((0, a > z),

+             (2*asin(sqrt((-a + z)/(-a + b)))/pi, b >= z),

+             (1, True))

+ 

  ... (1 more lines)
```
`u06` sympy/stats/crv_types.py (line 605)
```
-                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x>=0),

+                 (S.One/gamma(k/2)*lowergamma(k/2, x/2), x >= 0),

```
`u07` sympy/stats/crv_types.py (line 672)
```
+     def _cdf(self, x):

+         p, a, b = self.p, self.a, self.b

+         return Piecewise(((S.One + (S(x)/b)**-a)**-p, x>=0),

+                     (S.Zero, True))

+ 

```
`u08` sympy/stats/crv_types.py (line 700)
```
-     >>> from sympy.stats import Dagum, density

+     >>> from sympy.stats import Dagum, density, cdf

```
`u09` sympy/stats/crv_types.py (line 713)
```
+     >>> cdf(X)(z)

+     Piecewise(((1 + (z/b)**(-a))**(-p), z >= 0), (0, True))

+ 

+ 

```
`u10` sympy/stats/crv_types.py (line 724)
```
+ 

```
`u11` sympy/stats/crv_types.py (line 788)
```
-     return rv(name, GammaDistribution, (k, 1/l))

+     return rv(name, GammaDistribution, (k, S.One/l))

```
`u12` sympy/stats/crv_types.py (line 811)
```
-                 (S.One - exp(-self.rate*x), x>=0),

+                 (S.One - exp(-self.rate*x), x >= 0),

```
`u13` sympy/stats/crv_types.py (line 1044)
```
+     def _cdf(self, x):

+         a, s, m = self.a, self.s, self.m

+         return Piecewise((exp(-((x-m)/s)**(-a)), x >= m),

+                         (S.Zero, True))

+ 

```
`u14` sympy/stats/crv_types.py (line 1071)
```
-     >>> from sympy.stats import Frechet, density, E, std

+     >>> from sympy.stats import Frechet, density, E, std, cdf

```
`u15` sympy/stats/crv_types.py (line 1084)
```
+     >>> cdf(X)(z)

+      Piecewise((exp(-((-m + z)/s)**(-a)), m <= z), (0, True))

+ 

```
`u16` sympy/stats/crv_types.py (line 1113)
```
+     def _cdf(self, x):

+         k, theta = self.k, self.theta

+         return Piecewise(

+                     (lowergamma(k, S(x)/theta)/gamma(k), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u17` sympy/stats/crv_types.py (line 1188)
```
+ 

```
`u18` sympy/stats/crv_types.py (line 1202)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise((uppergamma(a,b/x)/gamma(a), x > 0),

+                         (S.Zero, True))

+ 

  ... (1 more lines)
```
`u19` sympy/stats/crv_types.py (line 1246)
```
+     >>> cdf(X)(z)

+     Piecewise((uppergamma(a, b/z)/gamma(a), z > 0), (0, True))

+ 

+ 

```
`u20` sympy/stats/crv_types.py (line 1257)
```
+ 

```
`u21` sympy/stats/crv_types.py (line 1325)
```
+ 

```
`u22` sympy/stats/crv_types.py (line 1373)
```
+ 

```
`u23` sympy/stats/crv_types.py (line 1387)
```
+     def _cdf(self, x):

+         a, b = self.a, self.b

+         return Piecewise(

+             (S.Zero, x < S.Zero),

+             (1 - (1 - x**a)**b, x <= S.One),

  ... (3 more lines)
```
`u24` sympy/stats/crv_types.py (line 1412)
```
-     >>> from sympy.stats import Kumaraswamy, density, E, variance

+     >>> from sympy.stats import Kumaraswamy, density, E, variance, cdf

```
`u25` sympy/stats/crv_types.py (line 1427)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0),

+             (-(-z**a + 1)**b + 1, z <= 1),

+             (1, True))

```
`u26` sympy/stats/crv_types.py (line 1447)
```
+     def _cdf(self, x):

+         mu, b = self.mu, self.b

+         return Piecewise(

+                     (S.Half*exp((x - mu)/b), x < mu),

+                     (S.One - S.Half*exp(-(x - mu)/b), x >= mu)

  ... (2 more lines)
```
`u27` sympy/stats/crv_types.py (line 1471)
```
-     >>> from sympy.stats import Laplace, density

+     >>> from sympy.stats import Laplace, density, cdf

```
`u28` sympy/stats/crv_types.py (line 1483)
```
+     >>> cdf(X)(z)

+     Piecewise((exp((-mu + z)/b)/2, mu > z),

+             (-exp((mu - z)/b)/2 + 1, True))

+ 

```
`u29` sympy/stats/crv_types.py (line 1503)
```
+     def _cdf(self, x):

+         mu, s = self.mu, self.s

+         return S.One/(1 + exp(-(x - mu)/s))

+ 

```
`u30` sympy/stats/crv_types.py (line 1527)
```
-     >>> from sympy.stats import Logistic, density

+     >>> from sympy.stats import Logistic, density, cdf

```
`u31` sympy/stats/crv_types.py (line 1539)
```
+     >>> cdf(X)(z)

+     1/(exp((mu - z)/s) + 1)

+ 

```
`u32` sympy/stats/crv_types.py (line 1567)
```
-                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x>0),

+                 (S.Half + S.Half*erf((log(x) - mean)/sqrt(2)/std), x > 0),

```
`u33` sympy/stats/crv_types.py (line 1713)
```
+     def _cdf(self, x):

+         mu, omega = self.mu, self.omega

+         return Piecewise(

+                     (lowergamma(mu, (mu/omega)*x**2)/gamma(mu), x > 0),

+                     (S.Zero, True))

  ... (1 more lines)
```
`u34` sympy/stats/crv_types.py (line 1740)
```
-     >>> from sympy.stats import Nakagami, density, E, variance

+     >>> from sympy.stats import Nakagami, density, E, variance, cdf

```
`u35` sympy/stats/crv_types.py (line 1769)
```
+     >>> cdf(X)(z)

+     Piecewise((lowergamma(mu, mu*z**2/omega)/gamma(mu), z > 0),

+             (0, True))

+ 

+ 

```
`u36` sympy/stats/crv_types.py (line 1948)
```
+ 

```
`u37` sympy/stats/crv_types.py (line 2039)
```
+ 

```
`u38` sympy/stats/crv_types.py (line 2229)
```
+     def _cdf(self, x):

+         nu = self.nu

+         return S.Half + x*gamma((nu+1)/2)*hyper((S.Half, (nu+1)/2),

+                                 (S(3)/2,), -x**2/nu)/(sqrt(pi*nu)*gamma(nu/2))

+ 

```
`u39` sympy/stats/crv_types.py (line 2254)
```
-     >>> from sympy.stats import StudentT, density, E, variance

+     >>> from sympy.stats import StudentT, density, E, variance, cdf

```
`u40` sympy/stats/crv_types.py (line 2276)
```
+     >>> cdf(X)(z)

+     1/2 + z*gamma(nu/2 + 1/2)*hyper((1/2, nu/2 + 1/2), (3/2,),

+                                 -z**2/nu)/(sqrt(pi)*sqrt(nu)*gamma(nu/2))

+ 

+ 

```
`u41` sympy/stats/crv_types.py (line 2288)
```
+ 

```
`u42` sympy/stats/crv_types.py (line 2299)
```
+ 

```
`u43` sympy/stats/crv_types.py (line 2556)
```
+     def _cdf(self, x):

+         n = self.n

+         k = Dummy("k")

+         return Piecewise((S.Zero, x < 0),

+                         (1/factorial(n)*Sum((-1)**k*binomial(n, k)*(x - k)**(n),

  ... (2 more lines)
```
`u44` sympy/stats/crv_types.py (line 2584)
```
-     >>> from sympy.stats import UniformSum, density

+     >>> from sympy.stats import UniformSum, density, cdf

```
`u45` sympy/stats/crv_types.py (line 2605)
```
+     >>> cdf(X)(z)

+     Piecewise((0, z < 0), (Sum((-1)**_k*(-_k + z)**n*binomial(n, _k),

+                     (_k, 0, floor(z)))/factorial(n), n >= z), (1, True))

+ 

+ 

  ... (7 more lines)
```

## Item 99  (sympy__sympy-20438)

**Issue:** `is_subset` gives wrong results @sylee957 Current status on `master`, ```python >>> a = FiniteSet(1, 2) >>> b = ProductSet(a, a) >>> c = FiniteSet((1, 1), (1, 2), (2, 1), (2, 2)) >>> b.intersection(c) == c.intersection(b) True >>> b.is_subset(c) >>> c.is_subset(b) True >>> Eq(b, c).simplify() Traceback (most recent call last): File "/usr/lib/python3.6/code.py", line 91, in runcode exec(code, self.locals) File "<console>", line 1, in <module> File "/home/czgdp1807ssd/sympy_project/sympy/sympy/core/basic.py", line 1655, in simplify return simplify(self, **kwargs) File "/home/czgdp1807ssd/sympy_project/sympy/sympy/simplify/simplify.py", line 559, in simplify return _eval_simplify(**kwargs) File "/home/czgdp1807ssd/sympy_project/sympy/sympy/core/relational.py", line 646, in _eval_simplify e = super(Equality, self)._eval_simplify(**kwargs) File "/home/czgdp1807ssd/sympy_project/sympy/sympy/co

>>> `u01` sympy/core/relational.py (line 304)
```
+         from sympy.core.expr import Expr

```
[W] `u02` sympy/core/relational.py (line 307)
```
+             if not isinstance(r.lhs, Expr) or not isinstance(r.rhs, Expr):

+                 return r

```
`u03` sympy/core/relational.py (line 559)
```
+         from sympy.core.expr import Expr

```
[W] `u04` sympy/core/relational.py (line 564)
```
+         if not isinstance(e.lhs, Expr) or not isinstance(e.rhs, Expr):

+             return e

```
[W] `u06` sympy/sets/handlers/comparison.py (line 58)
```
-     return None

+     return tfn[fuzzy_and(a.is_subset(b) for a, b in [(lhs, rhs), (rhs, lhs)])]

```
[W] `u07` sympy/sets/handlers/issubset.py (line 3)
```
- from sympy.sets.sets import FiniteSet, Interval, Set, Union

+ from sympy.sets.sets import FiniteSet, Interval, Set, Union, ProductSet

```
[W] `u08` sympy/sets/handlers/issubset.py (line 135)
```
+ 

+ @dispatch(ProductSet, FiniteSet)  # type: ignore # noqa:F811

+ def is_subset_sets(a_ps, b_fs): # noqa:F811

+     return fuzzy_and(b_fs.contains(x) for x in a_ps)

```
(other omitted units, not shown: u05 sympy/sets/handlers/comparison.py)

## Item 100  (sympy__sympy-13615)

**Issue:** Complement doesn't work when input is a mixture of Symbols and numbers ``` >>> a=FiniteSet(x,y,2) >>> b=Interval(-10,10) >>> Complement(a,b) {x, y} ``` `{x, y} \ [-10,10]` is expected as output.

>>> `u01` sympy/assumptions/sathandlers.py (line 2)
```
- from collections import MutableMapping, defaultdict

+ try:

+     from collections.abc import MutableMapping

+ except ImportError:  # pragma: no cover

+     from collections import MutableMapping

+ from collections import defaultdict

```
`u02` sympy/core/basic.py (line 2)
```
- from collections import Mapping, defaultdict

+ try:

+     from collections.abc import Mapping

+ except ImportError:  # pragma: no cover

+     from collections import Mapping

  ... (1 more lines)
```
`u03` sympy/core/containers.py (line 17)
```
+ try:

+     from collections.abc import MutableSet

+ except ImportError:  # pragma: no cover

+     from collections import MutableSet

+ 

```
`u04` sympy/core/containers.py (line 270)
```
- class OrderedSet(collections.MutableSet):

+ class OrderedSet(MutableSet):

```
`u05` sympy/plotting/plot.py (line 27)
```
- from collections import Callable

+ try:

+     from collections.abc import Callable

+ except ImportError:  # pragma: no cover

+     from collections import Callable

```
[W] `u06` sympy/sets/sets.py (line 219)
```
-             return FiniteSet(*[el for el in other if self.contains(el) != True])

+             # Handle element-wise membership carefully: if `self.contains(el)`

+             # is neither True nor False we cannot decide whether the element

+             # should be removed. In that case we keep the (partially reduced)

+             # result unevaluated as a Complement rather than assuming

  ... (15 more lines)
```

## Item 101  (django__django-16560)

**Issue:** Allow to customize the code attribute of ValidationError raised by BaseConstraint.validate Description It is currently possible to customize the violation_error_message of a ValidationError raised by a constraint but not the code. I'd like to add a new violation_error_message parameter to BaseConstraint to allow to easily add one. Currently, to achieve the same result, you have to subclass the constraint to tweak validate to catch and reraise the ValidationError. Since the documentation recommends to Provide a descriptive error code to the constructor: when raising a ValidationError in ​https://docs.djangoproject.com/en/4.1/ref/forms/validation/#raising-validationerror , I think it would make sense to provide this possibility for errors raised by constraints. If you think it would be a good idea, I'd be happy to work on a PR.

>>> `u01` django/contrib/postgres/constraints.py (line 35)
```
+         violation_error_code=None,

```
`u02` django/contrib/postgres/constraints.py (line 62)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(

+             name=name,

+             violation_error_message=violation_error_message,

+             violation_error_code=violation_error_code,

  ... (1 more lines)
```
`u03` django/contrib/postgres/constraints.py (line 152)
```
+                 and self.violation_error_code == other.violation_error_code

```
`u04` django/contrib/postgres/constraints.py (line 156)
```
-         return "<%s: index_type=%s expressions=%s name=%s%s%s%s%s>" % (

+         return "<%s: index_type=%s expressions=%s name=%s%s%s%s%s%s>" % (

```
`u05` django/contrib/postgres/constraints.py (line 170)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 or self.violation_error_code == self.default_violation_error_code

+                 else " violation_error_code=%r" % self.violation_error_code

  ... (1 more lines)
```
`u06` django/contrib/postgres/constraints.py (line 206)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(

+                     self.get_violation_error_message(),

+                     code=self.get_violation_error_code(),

+                 )

```
`u07` django/contrib/postgres/constraints.py (line 211)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(

+                     self.get_violation_error_message(),

+                     code=self.get_violation_error_code(),

+                 )

```
[W] `u09` django/db/models/constraints.py (line 20)
```
+     default_violation_error_code = None

```
[W] `u10` django/db/models/constraints.py (line 21)
```
+     violation_error_code = None

```
[W] `u11` django/db/models/constraints.py (line 23)
```
-     # def __init__(self, *, name, violation_error_message=None):

-     def __init__(self, *args, name=None, violation_error_message=None):

+     # def __init__(self, *, name, violation_error_message=None, violation_error_code=None):

+     def __init__(

+         self,

  ... (5 more lines)
```
[W] `u12` django/db/models/constraints.py (line 36)
```
+ 

+         if violation_error_code is not None:

+             self.violation_error_code = violation_error_code

+         else:

+             self.violation_error_code = self.default_violation_error_code

```
[W] `u14` django/db/models/constraints.py (line 67)
```
+     def get_violation_error_code(self):

+         return self.violation_error_code

+ 

```
[W] `u15` django/db/models/constraints.py (line 76)
```
+         if (

+             self.violation_error_code is not None

+             and self.violation_error_code != self.default_violation_error_code

+         ):

+             kwargs["violation_error_code"] = self.violation_error_code

```
[W] `u16` django/db/models/constraints.py (line 84)
```
-     def __init__(self, *, check, name, violation_error_message=None):

+     def __init__(

+         self, *, check, name, violation_error_message=None, violation_error_code=None

+     ):

```
[W] `u17` django/db/models/constraints.py (line 90)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(

+             name=name,

+             violation_error_message=violation_error_message,

+             violation_error_code=violation_error_code,

  ... (1 more lines)
```
[W] `u18` django/db/models/constraints.py (line 114)
```
-                 raise ValidationError(self.get_violation_error_message())

+                 raise ValidationError(

+                     self.get_violation_error_message(),

+                     code=self.get_violation_error_code(),

+                 )

```
[W] `u19` django/db/models/constraints.py (line 119)
```
-         return "<%s: check=%s name=%s%s>" % (

+         return "<%s: check=%s name=%s%s%s>" % (

```
[W] `u20` django/db/models/constraints.py (line 129)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 or self.violation_error_code == self.default_violation_error_code

+                 else " violation_error_code=%r" % self.violation_error_code

  ... (1 more lines)
```
[W] `u21` django/db/models/constraints.py (line 137)
```
+                 and self.violation_error_code == other.violation_error_code

```
[W] `u22` django/db/models/constraints.py (line 166)
```
+         violation_error_code=None,

```
[W] `u23` django/db/models/constraints.py (line 215)
```
-         super().__init__(name=name, violation_error_message=violation_error_message)

+         super().__init__(

+             name=name,

+             violation_error_message=violation_error_message,

+             violation_error_code=violation_error_code,

  ... (1 more lines)
```
[W] `u24` django/db/models/constraints.py (line 295)
```
-         return "<%s:%s%s%s%s%s%s%s%s>" % (

+         return "<%s:%s%s%s%s%s%s%s%s%s>" % (

```
[W] `u25` django/db/models/constraints.py (line 310)
```
+             (

+                 ""

+                 if self.violation_error_code is None

+                 or self.violation_error_code == self.default_violation_error_code

+                 else " violation_error_code=%r" % self.violation_error_code

  ... (1 more lines)
```
[W] `u26` django/db/models/constraints.py (line 323)
```
+                 and self.violation_error_code == other.violation_error_code

```
[W] `u27` django/db/models/constraints.py (line 387)
```
-                     raise ValidationError(self.get_violation_error_message())

+                     raise ValidationError(

+                         self.get_violation_error_message(),

+                         code=self.get_violation_error_code(),

+                     )

```
[W] `u28` django/db/models/constraints.py (line 402)
```
-                     raise ValidationError(self.get_violation_error_message())

+                     raise ValidationError(

+                         self.get_violation_error_message(),

+                         code=self.get_violation_error_code(),

+                     )

```
(other omitted units, not shown: u08 django/db/models/base.py; u13 django/db/models/constraints.py)

## Item 102  (django__django-15037)

**Issue:** Foreign key to a specific field is not handled in inspectdb Description (last modified by Tim Graham) if you have a DB like that CREATE TABLE foo ( id serial primary key, other_id int UNIQUE); CREATE TABLE bar ( id serial primary key, other_id int, constraint myconst FOREIGN KEY(other_id) references foo(other_id) ); the generated model for the bar table will have the other_id be a FK to foo and not foo(other_id). I'm attaching a potential fix for this. Sorry I had no time for the UTs.

[W] `u01` django/core/management/commands/inspectdb.py (line 118)
```
+                         ref_db_column, ref_db_table = relations[column_name]

```
[W] `u02` django/core/management/commands/inspectdb.py (line 122)
```
+                             ref_pk_column = connection.introspection.get_primary_key_column(cursor, ref_db_table)

+                             if ref_pk_column and ref_pk_column != ref_db_column:

+                                 extra_params['to_field'] = ref_db_column

```
>>> `u03` django/core/management/commands/inspectdb.py (line 123)
```
-                             "self" if relations[column_name][1] == table_name

-                             else table2model(relations[column_name][1])

+                             'self' if ref_db_table == table_name

+                             else table2model(ref_db_table)

```

## Item 103  (django__django-13933)

**Issue:** ModelChoiceField does not provide value of invalid choice when raising ValidationError Description (last modified by Aaron Wiegel) Compared with ChoiceField and others, ModelChoiceField does not show the value of the invalid choice when raising a validation error. Passing in parameters with the invalid value and modifying the default error message for the code invalid_choice should fix this. From source code: class ModelMultipleChoiceField(ModelChoiceField): """A MultipleChoiceField whose choices are a model QuerySet.""" widget = SelectMultiple hidden_widget = MultipleHiddenInput default_error_messages = { 'invalid_list': _('Enter a list of values.'), 'invalid_choice': _('Select a valid choice. %(value)s is not one of the' ' available choices.'), 'invalid_pk_value': _('“%(pk)s” is not a valid value.') } ... class ModelChoiceField(ChoiceField): """A ChoiceField whose choices are a model Q

>>> `u01` django/forms/models.py (line 1190)
```
-         'invalid_choice': _('Select a valid choice. That choice is not one of'

+         'invalid_choice': _('Select a valid choice. %(value)s is not one of'

```
[W] `u02` django/forms/models.py (line 1286)
```
-             raise ValidationError(self.error_messages['invalid_choice'], code='invalid_choice')

+             raise ValidationError(self.error_messages["invalid_choice"], code="invalid_choice", params={"value": value})

```

## Item 104  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u06` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u07` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u12` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u18` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         return not self == other

```
`u49` sympy/polys/polytools.py (line 4111)
```
-         return not f.__eq__(g)

+         return not f == g

```
`u50` sympy/polys/polytools.py (line 4120)
```
-             return f.__eq__(g)

+             return f == g

```
>>> `u51` sympy/polys/polytools.py (line 6702)
```
-         return not self.__eq__(other)

+         return not self == other

```
(other omitted units, not shown: u03 sympy/core/basic.py; u04 sympy/core/exprtools.py; u05 sympy/core/exprtools.py; u08 sympy/core/numbers.py; u09 sympy/core/numbers.py; u10 sympy/core/numbers.py; u11 sympy/core/numbers.py; u14 sympy/core/numbers.py; u15 sympy/core/numbers.py; u16 sympy/core/numbers.py; u17 sympy/core/numbers.py; u19 sympy/core/numbers.py; u20 sympy/core/numbers.py; u21 sympy/geometry/entity.py; u22 sympy/physics/optics/medium.py; u23 sympy/physics/optics/medium.py; u24 sympy/physics/vector/dyadic.py; u25 sympy/physics/vector/frame.py; u26 sympy/physics/vector/vector.py; u27 sympy/polys/agca/modules.py; u28 s)

## Item 105  (django__django-15161)

**Issue:** Use simplified paths for deconstruct of expressions Description Previously F() deconstructed to: django.db.models.expressions.F(). But since it can also be imported from django.db.models, ​PR #14047 changed it to deconstruct to django.db.models.F(). This simplifies generated migration code where it will be referenced only as from django.db import models / models.F(). As Mariusz pointed out on the PR, the same technique can be applied to other expressions, further simplifying generated migrations.

>>> `u01` django/db/models/expressions.py (line 392)
```
- @deconstructible

+ @deconstructible(path='django.db.models.Expression')

```
`u02` django/db/models/expressions.py (line 639)
```
+ @deconstructible(path='django.db.models.OuterRef')

```
[W] `u03` django/db/models/expressions.py (line 651)
```
+ @deconstructible(path='django.db.models.Func')

```
[W] `u04` django/db/models/expressions.py (line 731)
```
+ @deconstructible(path='django.db.models.Value')

```
`u05` django/db/models/expressions.py (line 912)
```
+ @deconstructible(path='django.db.models.ExpressionList')

```
[W] `u06` django/db/models/expressions.py (line 953)
```
+ @deconstructible(path='django.db.models.ExpressionWrapper')

```
[W] `u07` django/db/models/expressions.py (line 985)
```
+ @deconstructible(path='django.db.models.When')

```
[W] `u08` django/db/models/expressions.py (line 1052)
```
+ @deconstructible(path='django.db.models.Case')

```
`u09` django/db/models/expressions.py (line 1133)
```
+ @deconstructible(path='django.db.models.Subquery')

```
`u10` django/db/models/expressions.py (line 1190)
```
+ @deconstructible(path='django.db.models.Exists')

```
[W] `u11` django/db/models/expressions.py (line 1225)
```
+ @deconstructible(path='django.db.models.OrderBy')

```
`u12` django/db/models/expressions.py (line 1307)
```
+ @deconstructible(path='django.db.models.Window')

```
`u13` django/db/models/expressions.py (line 1412)
```
+ @deconstructible(path='django.db.models.WindowFrame')

```
`u14` django/db/models/expressions.py (line 1471)
```
+ @deconstructible(path='django.db.models.RowRange')

```
`u15` django/db/models/expressions.py (line 1478)
```
+ @deconstructible(path='django.db.models.ValueRange')

```

## Item 106  (django__django-14404)

**Issue:** catch_all_view() does not support FORCE_SCRIPT_NAME. Description (last modified by SlavaSkvortsov) catch_all_view returns redirect to '%s/' % request.path_info (script name cut off there) instead of '%s/' % request.path (with the script name) Patch - ​https://github.com/django/django/pull/14404

`u01` django/contrib/admin/sites.py (line 422)
```
-             path = '%s/' % request.path_info

```
>>> `u02` django/contrib/admin/sites.py (line 424)
```
-                 match = resolve(path, urlconf)

+                 match = resolve('%s/' % request.path_info, urlconf)

```
[W] `u03` django/contrib/admin/sites.py (line 429)
```
-                     return HttpResponsePermanentRedirect(path)

+                     return HttpResponsePermanentRedirect('%s/' % request.path)

```

## Item 107  (django__django-16315)

**Issue:** QuerySet.bulk_create() crashes on mixed case columns in unique_fields/update_fields. Description Not sure exactly how to phrase this, but when I I'm calling bulk_update on the manager for a class with db_column set on fields the SQL is invalid. Ellipses indicate other fields excluded for clarity. class ActivityBlackListed(models.Model): """ Originally sourced from Activity_BlackListed in /home/josh/PNDS_Interim_MIS-Data.accdb (13 records) """ class Meta: db_table = "Activity_BlackListed" blacklistid = models.IntegerField(primary_key=True, db_column="BlacklistID") sectorid = models.IntegerField(null=True, blank=True, db_column="SectorID") ... qs.bulk_create(instances, update_conflicts=True, update_fields=["sectorid", ...], unique_fields=["blacklistid"]) The "INSERT" code does take into account the db_columns INSERT INTO "Activity_BlackListed" ("BlacklistID",...) VALUES (%s, ...), The code

`u01` django/db/backends/mysql/operations.py (line 451)
```
+             update_fields = [

+                 field.column if hasattr(field, "column") else field

+                 for field in update_fields

+             ]

```
>>> `u02` django/db/backends/postgresql/operations.py (line 355)
```
+             unique_fields = [

+                 field.column if hasattr(field, "column") else field

+                 for field in unique_fields

+             ]

+             update_fields = [

+                 field.column if hasattr(field, "column") else field

+                 for field in update_fields

+             ]

```
[W] `u03` django/db/backends/sqlite3/operations.py (line 419)
```
+             unique_fields = [

+                 field.column if hasattr(field, "column") else field

+                 for field in unique_fields

+             ]

+             update_fields = [

  ... (3 more lines)
```
[W] `u04` django/db/models/query.py (line 700)
```
-             return OnConflict.IGNORE

+             return OnConflict.IGNORE, update_fields, unique_fields

```
[W] `u05` django/db/models/query.py (line 742)
```
-             return OnConflict.UPDATE

-         return None

+             return OnConflict.UPDATE, update_fields, unique_fields

+         return None, update_fields, unique_fields

```
[W] `u06` django/db/models/query.py (line 790)
```
-         on_conflict = self._check_bulk_create_options(

+         on_conflict, update_fields, unique_fields = self._check_bulk_create_options(

```

## Item 108  (sympy__sympy-16792)

**Issue:** autowrap with cython backend fails when array arguments do not appear in wrapped expr When using the cython backend for autowrap, it appears that the code is not correctly generated when the function in question has array arguments that do not appear in the final expression. A minimal counterexample is: ```python from sympy.utilities.autowrap import autowrap from sympy import MatrixSymbol import numpy as np x = MatrixSymbol('x', 2, 1) expr = 1.0 f = autowrap(expr, args=(x,), backend='cython') f(np.array([[1.0, 2.0]])) ``` This should of course return `1.0` but instead fails with: ```python TypeError: only size-1 arrays can be converted to Python scalars ``` A little inspection reveals that this is because the corresponding C function is generated with an incorrect signature: ```C double autofunc(double x) { double autofunc_result; autofunc_result = 1.0; return autofunc_result; } ``` (`x`

`u03` sympy/utilities/codegen.py (line 719)
```
-             # if the user has supplied IndexedBase instances, we'll accept that

+             # If the user has supplied IndexedBase instances, we'll accept that.

+             # Preserve array dimensional metadata for arguments even if they do

+             # not appear in the expression. This is important for wrapper

+             # generation (e.g. Cython) where array-ness impacts the C signature.

```
[W] `u04` sympy/utilities/codegen.py (line 721)
```
+             array_arg_metadata = {}

```
[W] `u05` sympy/utilities/codegen.py (line 723)
```
-                     new_sequence.append(arg.label)

+                     label = arg.label

+                     new_sequence.append(label)

+                     shape = getattr(arg, 'shape', None)

+                     if shape:

  ... (10 more lines)
```
[W] `u06` sympy/utilities/codegen.py (line 741)
```
-                     new_args.append(InputArgument(symbol))

+                     metadata = array_arg_metadata.get(symbol, {})

+                     # In case a MatrixSymbol was supplied directly (and thus

+                     # kept in the argument sequence), infer dimensions from the

+                     # symbol itself.

  ... (5 more lines)
```
`u07` sympy/utilities/codegen.py (line 1382)
```
-             # if the user has supplied IndexedBase instances, we'll accept that

+             # If the user has supplied IndexedBase instances, we'll accept that.

+             # Preserve array dimensional metadata for arguments even if they do

+             # not appear in the expression. This is important for wrapper

+             # generation (e.g. Cython) where array-ness impacts the C signature.

```
[W] `u08` sympy/utilities/codegen.py (line 1384)
```
+             array_arg_metadata = {}

```
[W] `u09` sympy/utilities/codegen.py (line 1386)
```
-                     new_sequence.append(arg.label)

+                     label = arg.label

+                     new_sequence.append(label)

+                     shape = getattr(arg, 'shape', None)

+                     if shape:

  ... (10 more lines)
```
`u10` sympy/utilities/codegen.py (line 1404)
```
-                     new_args.append(InputArgument(symbol))

+                     metadata = array_arg_metadata.get(symbol, {})

+                     # In case a MatrixSymbol was supplied directly (and thus

+                     # kept in the argument sequence), infer dimensions from the

+                     # symbol itself.

  ... (5 more lines)
```
`u11` sympy/utilities/codegen.py (line 1590)
```
-             # if the user has supplied IndexedBase instances, we'll accept that

+             # If the user has supplied IndexedBase instances, we'll accept that.

+             # Preserve array dimensional metadata for arguments even if they do

+             # not appear in the expression. This is important for wrapper

+             # generation (e.g. Cython) where array-ness impacts the C signature.

```
[W] `u12` sympy/utilities/codegen.py (line 1592)
```
+             array_arg_metadata = {}

```
[W] `u13` sympy/utilities/codegen.py (line 1594)
```
-                     new_sequence.append(arg.label)

+                     label = arg.label

+                     new_sequence.append(label)

+                     shape = getattr(arg, 'shape', None)

+                     if shape:

  ... (10 more lines)
```
`u14` sympy/utilities/codegen.py (line 1612)
```
-                     new_args.append(InputArgument(symbol))

+                     metadata = array_arg_metadata.get(symbol, {})

+                     # In case a MatrixSymbol was supplied directly (and thus

+                     # kept in the argument sequence), infer dimensions from the

+                     # symbol itself.

  ... (5 more lines)
```
>>> `u15` sympy/utilities/codegen.py (line 1821)
```
-             # if the user has supplied IndexedBase instances, we'll accept that

+             # If the user has supplied IndexedBase instances, we'll accept that.

+             # Preserve array dimensional metadata for arguments even if they do

+             # not appear in the expression. This is important for wrapper

+             # generation (e.g. Cython) where array-ness impacts the C signature.

```
[W] `u16` sympy/utilities/codegen.py (line 1823)
```
+             array_arg_metadata = {}

```
[W] `u17` sympy/utilities/codegen.py (line 1825)
```
-                     new_sequence.append(arg.label)

+                     label = arg.label

+                     new_sequence.append(label)

+                     shape = getattr(arg, 'shape', None)

+                     if shape:

  ... (10 more lines)
```
`u18` sympy/utilities/codegen.py (line 1843)
```
-                     new_args.append(InputArgument(symbol))

+                     metadata = array_arg_metadata.get(symbol, {})

+                     # In case a MatrixSymbol was supplied directly (and thus

+                     # kept in the argument sequence), infer dimensions from the

+                     # symbol itself.

  ... (5 more lines)
```
(other omitted units, not shown: u01 sympy/utilities/autowrap.py; u02 sympy/utilities/autowrap.py)

## Item 109  (django__django-15161)

**Issue:** Use simplified paths for deconstruct of expressions Description Previously F() deconstructed to: django.db.models.expressions.F(). But since it can also be imported from django.db.models, ​PR #14047 changed it to deconstruct to django.db.models.F(). This simplifies generated migration code where it will be referenced only as from django.db import models / models.F(). As Mariusz pointed out on the PR, the same technique can be applied to other expressions, further simplifying generated migrations.

`u01` django/db/models/aggregates.py (line 10)
```
+ from django.utils.deconstruct import deconstructible

```
>>> `u02` django/db/models/aggregates.py (line 16)
```
+ @deconstructible(path='django.db.models.Aggregate')

```
`u03` django/db/models/aggregates.py (line 108)
```
+ @deconstructible(path='django.db.models.Avg')

```
`u04` django/db/models/aggregates.py (line 114)
```
+ @deconstructible(path='django.db.models.Count')

```
`u05` django/db/models/aggregates.py (line 129)
```
+ @deconstructible(path='django.db.models.Max')

```
`u06` django/db/models/aggregates.py (line 134)
```
+ @deconstructible(path='django.db.models.Min')

```
`u07` django/db/models/aggregates.py (line 139)
```
+ @deconstructible(path='django.db.models.StdDev')

```
`u08` django/db/models/aggregates.py (line 150)
```
+ @deconstructible(path='django.db.models.Sum')

```
`u09` django/db/models/aggregates.py (line 156)
```
+ @deconstructible(path='django.db.models.Variance')

```
[W] `u12` django/db/models/expressions.py (line 653)
```
+ @deconstructible(path='django.db.models.Func')

```
[W] `u13` django/db/models/expressions.py (line 733)
```
+ @deconstructible(path='django.db.models.Value')

```
[W] `u15` django/db/models/expressions.py (line 955)
```
+ @deconstructible(path='django.db.models.ExpressionWrapper')

```
[W] `u16` django/db/models/expressions.py (line 987)
```
+ @deconstructible(path='django.db.models.When')

```
[W] `u17` django/db/models/expressions.py (line 1054)
```
+ @deconstructible(path='django.db.models.Case')

```
[W] `u18` django/db/models/expressions.py (line 1227)
```
+ @deconstructible(path='django.db.models.OrderBy')

```
(other omitted units, not shown: u10 django/db/models/expressions.py; u11 django/db/models/expressions.py; u14 django/db/models/expressions.py; u19 django/db/models/expressions.py; u20 django/db/models/expressions.py; u21 django/db/models/expressions.py; u22 django/db/models/expressions.py)

## Item 110  (sympy__sympy-23262)

**Issue:** Python code printer not respecting tuple with one element Hi, Thanks for the recent updates in SymPy! I'm trying to update my code to use SymPy 1.10 but ran into an issue with the Python code printer. MWE: ```python import inspect from sympy import lambdify inspect.getsource(lambdify([], tuple([1]))) ``` SymPy 1.9 and under outputs: ``` 'def _lambdifygenerated():\n return (1,)\n' ``` But SymPy 1.10 gives ``` 'def _lambdifygenerated():\n return (1)\n' ``` Note the missing comma after `1` that causes an integer to be returned instead of a tuple. For tuples with two or more elements, the generated code is correct: ```python inspect.getsource(lambdify([], tuple([1, 2]))) ``` In SymPy 1.10 and under, outputs: ``` 'def _lambdifygenerated():\n return (1, 2)\n' ``` This result is expected. Not sure if this is a regression. As this breaks my program which assumes the return type to always be a tu

>>> `u01` sympy/utilities/lambdify.py (line 958)
```
+             # list: [a, b, ...]

```
`u02` sympy/utilities/lambdify.py (line 959)
```
+             inner = ', '.join(_recursive_to_string(doprint, e) for e in arg)

+             return left + inner + right

```
[W] `u03` sympy/utilities/lambdify.py (line 960)
```
+             # tuple: (a, b, ...). For single-element tuples we must

+             # include the trailing comma to ensure Python interprets it

+             # as a tuple: (a,)

+             if len(arg) == 1:

+                 return "(" + _recursive_to_string(doprint, arg[0]) + ",)"

```
`u04` sympy/utilities/lambdify.py (line 961)
```
+             inner = ', '.join(_recursive_to_string(doprint, e) for e in arg)

+             return left + inner + right

```
`u05` sympy/utilities/lambdify.py (line 963)
```
-         return left +', '.join(_recursive_to_string(doprint, e) for e in arg) + right

```

## Item 111  (sympy__sympy-23262)

**Issue:** Python code printer not respecting tuple with one element Hi, Thanks for the recent updates in SymPy! I'm trying to update my code to use SymPy 1.10 but ran into an issue with the Python code printer. MWE: ```python import inspect from sympy import lambdify inspect.getsource(lambdify([], tuple([1]))) ``` SymPy 1.9 and under outputs: ``` 'def _lambdifygenerated():\n return (1,)\n' ``` But SymPy 1.10 gives ``` 'def _lambdifygenerated():\n return (1)\n' ``` Note the missing comma after `1` that causes an integer to be returned instead of a tuple. For tuples with two or more elements, the generated code is correct: ```python inspect.getsource(lambdify([], tuple([1, 2]))) ``` In SymPy 1.10 and under, outputs: ``` 'def _lambdifygenerated():\n return (1, 2)\n' ``` This result is expected. Not sure if this is a regression. As this breaks my program which assumes the return type to always be a tu

`u01` sympy/utilities/lambdify.py (line 959)
```
+             return left + ', '.join(_recursive_to_string(doprint, e) for e in arg) + right

```
[W] `u02` sympy/utilities/lambdify.py (line 960)
```
-             left, right = "()"

+             if len(arg) == 0:

+                 return "()"

+             elif len(arg) == 1:

+                 return "(" + _recursive_to_string(doprint, arg[0]) + ",)"

  ... (3 more lines)
```
`u03` sympy/utilities/lambdify.py (line 963)
```
-         return left +', '.join(_recursive_to_string(doprint, e) for e in arg) + right

```
>>> `u04` sympy/utilities/lambdify.py (line 969)
```
- 

```

## Item 112  (django__django-15161)

**Issue:** Use simplified paths for deconstruct of expressions Description Previously F() deconstructed to: django.db.models.expressions.F(). But since it can also be imported from django.db.models, ​PR #14047 changed it to deconstruct to django.db.models.F(). This simplifies generated migration code where it will be referenced only as from django.db import models / models.F(). As Mariusz pointed out on the PR, the same technique can be applied to other expressions, further simplifying generated migrations.

`u01` django/db/models/expressions.py (line 392)
```
- @deconstructible

+ @deconstructible(path='django.db.models.Expression')

```
`u02` django/db/models/expressions.py (line 639)
```
+ @deconstructible(path='django.db.models.OuterRef')

```
[W] `u03` django/db/models/expressions.py (line 651)
```
+ @deconstructible(path='django.db.models.Func')

```
[W] `u04` django/db/models/expressions.py (line 731)
```
+ @deconstructible(path='django.db.models.Value')

```
`u05` django/db/models/expressions.py (line 912)
```
+ @deconstructible(path='django.db.models.ExpressionList')

```
[W] `u06` django/db/models/expressions.py (line 953)
```
+ @deconstructible(path='django.db.models.ExpressionWrapper')

```
[W] `u07` django/db/models/expressions.py (line 985)
```
+ @deconstructible(path='django.db.models.When')

```
[W] `u08` django/db/models/expressions.py (line 1052)
```
+ @deconstructible(path='django.db.models.Case')

```
>>> `u09` django/db/models/expressions.py (line 1133)
```
+ @deconstructible(path='django.db.models.Subquery')

```
`u10` django/db/models/expressions.py (line 1190)
```
+ @deconstructible(path='django.db.models.Exists')

```
[W] `u11` django/db/models/expressions.py (line 1225)
```
+ @deconstructible(path='django.db.models.OrderBy')

```
`u12` django/db/models/expressions.py (line 1307)
```
+ @deconstructible(path='django.db.models.Window')

```
`u13` django/db/models/expressions.py (line 1412)
```
+ @deconstructible(path='django.db.models.WindowFrame')

```
`u14` django/db/models/expressions.py (line 1471)
```
+ @deconstructible(path='django.db.models.RowRange')

```
`u15` django/db/models/expressions.py (line 1478)
```
+ @deconstructible(path='django.db.models.ValueRange')

```

## Item 113  (sympy__sympy-12489)

**Issue:** combinatorics.Permutation can't be subclassed properly I stumbled across a subclassing issue with `combinatorics.Permutation`: The object creation is done in `Permutation.__new__`, but internally the function `_af_new` is used (which itself is a reference to the static method `Permutation._af_new`). This method eventually creates the object calling `Basic.__new__(Perm, perm)` (`Perm` is a reference to `Permutation`). In the end, this makes subclassing `Permutation` impossible (besides overriding `Permutation._af_new` as always instances of `Permutation` are returned. An elegant solution would be to stick to Python's instance creation mechanisms, i.e. use classmethods where appropriate (`__new__` is one) and use the mandatory reference to the class (the first argument of a classmethod) the method is called on for instance creation. I'm completely new to sympy development and encountered t

[W] `u01` sympy/combinatorics/permutations.py (line 859)
```
-             return _af_new(list(range(size or 0)))

+             return cls._af_new(list(range(size or 0)))

```
[W] `u02` sympy/combinatorics/permutations.py (line 861)
```
-             return _af_new(Cycle(*args).list(size))

+             return cls._af_new(Cycle(*args).list(size))

```
`u03` sympy/combinatorics/permutations.py (line 864)
```
-             if isinstance(a, Perm):  # g

-                 if size is None or size == a.size:

+             if isinstance(a, Permutation):  # g

+                 if size is None:

+                     size = a.size

  ... (1 more lines)
```
[W] `u04` sympy/combinatorics/permutations.py (line 867)
```
-                 return Perm(a.array_form, size=size)

+                 return cls(a.array_form, size=size)

```
>>> `u05` sympy/combinatorics/permutations.py (line 869)
```
-                 return _af_new(a.list(size))

+                 return cls._af_new(a.list(size))

```
[W] `u06` sympy/combinatorics/permutations.py (line 871)
```
-                 return _af_new(list(range(a + 1)))

+                 return cls._af_new(list(range(a + 1)))

```
[W] `u07` sympy/combinatorics/permutations.py (line 926)
```
-     @staticmethod

-     def _af_new(perm):

+     @classmethod

+     def _af_new(cls, perm):

```
[W] `u08` sympy/combinatorics/permutations.py (line 946)
```
-         p = Basic.__new__(Perm, perm)

+         p = Basic.__new__(cls, perm)

```
`u09` sympy/combinatorics/permutations.py (line 1228)
```
-         rv = _af_new(_af_rmuln(*a))

-         return rv

+         perm = _af_rmuln(*a)

+         return type(args[-1])._af_new(perm)

```
`u10` sympy/combinatorics/permutations.py (line 1237)
```
-         return _af_new(_af_rmul(a, b))

+         perm = _af_rmul(a, b)

+         return type(other)._af_new(perm)

```
`u11` sympy/combinatorics/permutations.py (line 1241)
```
-         return Perm(other)*self

+         return type(self)(other)*self

```
[W] `u12` sympy/combinatorics/permutations.py (line 1302)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
`u13` sympy/combinatorics/permutations.py (line 1339)
```
-         if type(n) == Perm:

+         if isinstance(n, Permutation):

```
[W] `u14` sympy/combinatorics/permutations.py (line 1343)
```
-         return _af_new(_af_pow(self.array_form, n))

+         return self._af_new(_af_pow(self.array_form, n))

```
[W] `u15` sympy/combinatorics/permutations.py (line 1438)
```
-         return _af_new(a)

+         return self._af_new(a)

```
`u16` sympy/combinatorics/permutations.py (line 1479)
```
-     def from_sequence(self, i, key=None):

+     def from_sequence(cls, i, key=None):

```
`u17` sympy/combinatorics/permutations.py (line 1501)
```
-         return ~Permutation([i[1] for i in ic])

+         return ~cls([i[1] for i in ic])

```
[W] `u18` sympy/combinatorics/permutations.py (line 1521)
```
-         return _af_new(_af_invert(self._array_form))

+         return self._af_new(_af_invert(self._array_form))

```
`u19` sympy/combinatorics/permutations.py (line 1631)
```
-         return _af_new(perm)

+         return self._af_new(perm)

```
[W] `u20` sympy/combinatorics/permutations.py (line 1634)
```
-     def unrank_nonlex(self, n, r):

+     def unrank_nonlex(cls, n, r):

```
[W] `u21` sympy/combinatorics/permutations.py (line 1663)
```
-         return _af_new(id_perm)

+         return cls._af_new(id_perm)

```
`u22` sympy/combinatorics/permutations.py (line 1726)
```
-         return Perm.unrank_nonlex(self.size, r + 1)

+         return type(self).unrank_nonlex(self.size, r + 1)

```
[W] `u23` sympy/combinatorics/permutations.py (line 2127)
```
-         return _af_new([a[b[inva[i]]] for i in invb])

+         return self._af_new([a[b[inva[i]]] for i in invb])

```
`u24` sympy/combinatorics/permutations.py (line 2392)
```
-     def unrank_trotterjohnson(self, size, rank):

+     def unrank_trotterjohnson(cls, size, rank):

```
`u25` sympy/combinatorics/permutations.py (line 2425)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
`u26` sympy/combinatorics/permutations.py (line 2479)
```
-         return _af_new(pi)

+         return self._af_new(pi)

```
`u27` sympy/combinatorics/permutations.py (line 2663)
```
-     def josephus(self, m, n, s=1):

+     def josephus(cls, m, n, s=1):

```
`u28` sympy/combinatorics/permutations.py (line 2709)
```
-         return Perm(perm)

+         return cls._af_new(perm)

```
[W] `u29` sympy/combinatorics/permutations.py (line 2712)
```
-     def from_inversion_vector(self, inversion):

+     def from_inversion_vector(cls, inversion):

```
[W] `u30` sympy/combinatorics/permutations.py (line 2736)
```
-         return _af_new(perm)

+         return cls._af_new(perm)

```
[W] `u31` sympy/combinatorics/permutations.py (line 2739)
```
-     def random(self, n):

+     def random(cls, n):

```
[W] `u32` sympy/combinatorics/permutations.py (line 2755)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```
`u33` sympy/combinatorics/permutations.py (line 2758)
```
-     def unrank_lex(self, size, rank):

+     def unrank_lex(cls, size, rank):

```
`u34` sympy/combinatorics/permutations.py (line 2789)
```
-         return _af_new(perm_array)

+         return cls._af_new(perm_array)

```

## Item 114  (django__django-15554)

**Issue:** Using multiple FilteredRelation with different filters but for same relation is ignored. Description (last modified by lind-marcus) I have a relation that ALWAYS have at least 1 entry with is_all=True and then I have an optional entry that could have is_all=False but instead have zone set. I'm trying to use FilteredRelation together with Case(When()) to ensure that it use the zone level one (if exist) and fall back on "All" if zone do not exist. from django.db.models import FilteredRelation qs.alias( relation_zone=FilteredRelation( "myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")) ), relation_all=FilteredRelation( "myrelation__nested", condition=Q(myrelation__nested__is_all=True) ), price_zone=F("relation_zone__price") ).annotate( price_final=Case( When( price_zone__isnull=True, then=F("relation_all__price"), ), default=F("price_zone") ) ) I noticed that when using mu

[W] `u01` django/db/models/sql/datastructures.py (line 164)
```
-         # Ignore filtered_relation in equality check.

-         return self.identity[:-1] == other.identity[:-1]

+         # The join type and table alias are intentionally ignored in equality

+         # checks (see Join.identity). However, a filtered relation changes the

+         # generated SQL (additional predicates in the ON clause) and must be

  ... (26 more lines)
```
>>> `u02` django/db/models/sql/query.py (line 1042)
```
-         alias, _ = self.table_alias(

-             join.table_name, create=True, filtered_relation=join.filtered_relation

-         )

+         if join.table_alias is not None and join.table_alias not in self.alias_map:

+             alias = join.table_alias

+             alias_list = self.table_map.get(join.table_name)

+             if alias_list:

+                 alias_list.append(alias)

+             else:

+                 self.table_map[join.table_name] = [alias]

+             self.alias_refcount[alias] = 1

+         else:

+             alias, _ = self.table_alias(

+                 join.table_name, create=True, filtered_relation=join.filtered_relation

+             )

```

## Item 115  (django__django-12858)

**Issue:** models.E015 is raised when ordering uses lookups that are not transforms. Description ./manage.py check SystemCheckError: System check identified some issues: ERRORS: app.Stock: (models.E015) 'ordering' refers to the nonexistent field, related field, or lookup 'supply__product__parent__isnull'. However this ordering works fine: >>> list(Stock.objects.order_by('supply__product__parent__isnull').values_list('pk', flat=True)[:5]) [1292, 1293, 1300, 1295, 1294] >>> list(Stock.objects.order_by('-supply__product__parent__isnull').values_list('pk', flat=True)[:5]) [108, 109, 110, 23, 107] I believe it was fine until #29408 was implemented. Stock.supply is a foreign key to Supply, Supply.product is a foreign key to Product, Product.parent is a ForeignKey('self', models.CASCADE, null=True)

[W] `u01` django/db/models/base.py (line 1749)
```
-                     if fld is None or fld.get_transform(part) is None:

+                     invalid_ordering = False

+                     if fld is None:

+                         invalid_ordering = True

+                     elif fld.get_transform(part) is None:

  ... (4 more lines)
```
[W] `u03` django/db/models/lookups.py (line 21)
```
+     # Allow some lookups to be used without an explicit RHS in contexts

+     # that only accept expressions (e.g. QuerySet.order_by()) by opting-in

+     # and providing a fixed RHS value.

+     can_use_as_transform = False

+     default_rhs = None

  ... (1 more lines)
```
[W] `u04` django/db/models/lookups.py (line 491)
```
+     can_use_as_transform = True

+     default_rhs = True

+ 

```
`u05` django/db/models/sql/query.py (line 25)
```
- from django.db.models.expressions import BaseExpression, Col, F, OuterRef, Ref

+ from django.db.models.expressions import BaseExpression, Col, F, LookupExpression, OuterRef, Ref

```
>>> `u06` django/db/models/sql/query.py (line 1187)
```
+ 

+         lookup_class = lhs.get_lookup(name)

+         if lookup_class and getattr(lookup_class, 'can_use_as_transform', False):

+             return LookupExpression(lhs, lookup_class, getattr(lookup_class, 'default_rhs', None))

+ 

+         output_field = lhs.output_field.__class__

+         suggested_lookups = difflib.get_close_matches(name, output_field.get_lookups())

+         if suggested_lookups:

+             suggestion = ', perhaps you meant %s?' % ' or '.join(suggested_lookups)

```
`u07` django/db/models/sql/query.py (line 1188)
```
-             output_field = lhs.output_field.__class__

-             suggested_lookups = difflib.get_close_matches(name, output_field.get_lookups())

-             if suggested_lookups:

-                 suggestion = ', perhaps you meant %s?' % ' or '.join(suggested_lookups)

-             else:

  ... (10 more lines)
```
(other omitted units, not shown: u02 django/db/models/expressions.py)

## Item 116  (django__django-14500)

**Issue:** Squashed migration is not marked as unapplied Description (last modified by Markus Holtermann) When unapplying a squashed migration and the replaced migration files are still around, the MigrationExecutor mark the squash migration as unapplied, too, not only the replaced migrations.

>>> `u01` django/db/migrations/executor.py (line 252)
```
-         # For replacement migrations, record individual statuses

+         # For replacement migrations, record individual statuses.

+         #

+         # Squashed migrations may also have been recorded as applied in

+         # django_migrations (e.g. by check_replacements()). When reversing a

+         # squashed migration, ensure its own record is removed as well.

```
[W] `u02` django/db/migrations/executor.py (line 256)
```
+             self.recorder.record_unapplied(migration.app_label, migration.name)

```

## Item 117  (django__django-14053)

**Issue:** HashedFilesMixin's post_process() yields multiple times for the same file Description As part of fixing #24452, the implementation of HashedFilesMixin (used by both ManifestStaticFilesStorage and CachedStaticFilesStorage) was changed such that it performs several passes against the found files, therefore ensuring that nested references between the files are correctly handled. Performing these several passes is both necessary and not a problem in itself, however at present post_process() returns (via yield) the same original filename multiple times back to collectstatic's collect(). For example using Django 1.11.5 with the contrib.admin app enabled: $ ./manage.py collectstatic --noinput | grep 'admin/css/base.css' Copying '/home/vagrant/python/lib/python2.7/site-packages/django/contrib/admin/static/admin/css/base.css' Post-processed 'admin/css/base.css' as 'admin/css/base.31652d31b392.css

[W] `u01` django/contrib/staticfiles/storage.py (line 230)
```
+         results = {}

```
[W] `u02` django/contrib/staticfiles/storage.py (line 231)
```
-             yield name, hashed_name, processed

+             if isinstance(processed, Exception):

+                 yield name, hashed_name, processed

+             else:

+                 results[name] = (hashed_name, processed)

```
`u03` django/contrib/staticfiles/storage.py (line 238)
```
-                 yield name, hashed_name, processed

+                 if isinstance(processed, Exception):

+                     yield name, hashed_name, processed

+                 else:

+                     # Update result for this file (keep latest hashed_name, combine processed flags)

  ... (5 more lines)
```
`u04` django/contrib/staticfiles/storage.py (line 247)
```
+         # Yield accumulated results

+         for name, (hashed_name, processed) in results.items():

+             yield name, hashed_name, processed

+ 

```
>>> `u05` django/contrib/staticfiles/storage.py (line 250)
```
+ 

```

## Item 118  (django__django-13933)

**Issue:** ModelChoiceField does not provide value of invalid choice when raising ValidationError Description (last modified by Aaron Wiegel) Compared with ChoiceField and others, ModelChoiceField does not show the value of the invalid choice when raising a validation error. Passing in parameters with the invalid value and modifying the default error message for the code invalid_choice should fix this. From source code: class ModelMultipleChoiceField(ModelChoiceField): """A MultipleChoiceField whose choices are a model QuerySet.""" widget = SelectMultiple hidden_widget = MultipleHiddenInput default_error_messages = { 'invalid_list': _('Enter a list of values.'), 'invalid_choice': _('Select a valid choice. %(value)s is not one of the' ' available choices.'), 'invalid_pk_value': _('“%(pk)s” is not a valid value.') } ... class ModelChoiceField(ChoiceField): """A ChoiceField whose choices are a model Q

>>> `u01` django/forms/models.py (line 1190)
```
-         'invalid_choice': _('Select a valid choice. That choice is not one of'

+         'invalid_choice': _('Select a valid choice. %(value)s is not one of'

```
[W] `u02` django/forms/models.py (line 1286)
```
-             raise ValidationError(self.error_messages['invalid_choice'], code='invalid_choice')

+             raise ValidationError(self.error_messages['invalid_choice'], code='invalid_choice', params={'value': value})

```

## Item 119  (django__django-12039)

**Issue:** Use proper whitespace in CREATE INDEX statements Description (last modified by Hannes Ljungberg) Creating an index through: index = Index( fields=['-name’], name='idx' ) Will generate the valid but not so pretty CREATE INDEX statement: CREATE INDEX "idx" ON "schema_author" ("name"DESC) The following would be expected: CREATE INDEX "idx" ON "schema_author" ("name" DESC) This was partially fixed for indexes using opclasses in https://code.djangoproject.com/ticket/30903#ticket but it introduced a new quirk when opclasses is used without explicit ordering: index = Index( fields=['name’], name='idx' opclasses=['text_pattern_ops’] ) Will result in: CREATE INDEX "idx" ON "schema_author" (“name” text_pattern_ops ) Note the whitespace after text_pattern_ops. When used with a descending order it will look correct. Unfortunately in the fix in #30903 it was assumed that the col_suffixes passed to dj

[W] `u01` django/db/backends/ddl_references.py (line 86)
```
-                 return self.quote_name(column) + self.col_suffixes[idx]

+                 suffix = self.col_suffixes[idx]

```
[W] `u02` django/db/backends/ddl_references.py (line 89)
```
+             if suffix:

+                 return self.quote_name(column) + ' ' + suffix

+             else:

+                 return self.quote_name(column)

```
`u03` django/db/backends/ddl_references.py (line 114)
```
-             col = '{} {}'.format(self.quote_name(column), self.opclasses[idx])

+             quoted = self.quote_name(column)

+             opclass = self.opclasses[idx]

+             if opclass:

+                 col = '{} {}'.format(quoted, opclass)

  ... (2 more lines)
```
`u04` django/db/backends/ddl_references.py (line 116)
```
-                 col = '{} {}'.format(col, self.col_suffixes[idx])

+                 suffix = self.col_suffixes[idx]

```
>>> `u05` django/db/backends/ddl_references.py (line 118)
```
-                 pass

+                 suffix = ''

+             if suffix:

+                 col = '{} {}'.format(col, suffix)

```

## Item 120  (sympy__sympy-13877)

**Issue:** Matrix determinant raises Invalid NaN comparison with particular symbolic entries >>> from sympy import * >>> from sympy.abc import a >>> f = lambda n: det(Matrix([[i + a*j for i in range(n)] for j in range(n)])) >>> f(1) 0 >>> f(2) -a >>> f(3) 2*a*(a + 2) + 2*a*(2*a + 1) - 3*a*(2*a + 2) >>> f(4) 0 >>> f(5) nan >>> f(6) Traceback (most recent call last): File "<pyshell#4>", line 1, in <module> f(6) File "<pyshell#2>", line 1, in <lambda> f = lambda n: det(Matrix([[i + a*j for i in range(n)] for j in range(n)])) File "C:\Users\E\AppData\Local\Programs\Python\Python36\lib\site-packages\sympy\matrices\expressions\determinant.py", line 53, in det return Determinant(matexpr).doit() File "C:\Users\E\AppData\Local\Programs\Python\Python36\lib\site-packages\sympy\matrices\expressions\determinant.py", line 37, in doit return self.arg._eval_determinant() File "C:\Users\E\AppData\Local\Programs\Pyt

[W] `u07` sympy/matrices/matrices.py (line 210)
```
-                     cancel(ret)

+                     ret = cancel(ret)

```
`u14` sympy/tensor/array/arrayop.py (line 105)
```
-         if not isinstance(axes_group, collections.Iterable):

+         if not isinstance(axes_group, collections.abc.Iterable):

```
>>> `u15` sympy/tensor/array/arrayop.py (line 192)
```
-     array_types = (collections.Iterable, MatrixBase, NDimArray)

+     array_types = (collections.abc.Iterable, MatrixBase, NDimArray)

```
(other omitted units, not shown: u01 sympy/core/basic.py; u02 sympy/core/containers.py; u03 sympy/core/function.py; u04 sympy/core/function.py; u05 sympy/matrices/common.py; u06 sympy/matrices/common.py; u08 sympy/matrices/matrices.py; u09 sympy/matrices/sparse.py; u10 sympy/physics/mechanics/linearize.py; u11 sympy/physics/units/util.py; u12 sympy/plotting/plot.py; u13 sympy/printing/conventions.py; u16 sympy/tensor/array/ndim_array.py; u17 sympy/tensor/array/ndim_array.py; u18 sympy/tensor/array/ndim_array.py; u19 sympy/tensor/array/ndim_array.py; u20 sympy/tensor/array/ndim_array.py; u21 sympy/tensor/array/ndim_array.py; u)

## Item 121  (sympy__sympy-14531)

**Issue:** StrPrinter setting are not respected by certain subexpressions For example, ``` >>> sstr(x + S(1)/2, sympy_integers=True) 'x + S(1)/2' >>> sstr(Eq(x, S(1)/2), sympy_integers=True) 'Eq(x, 1/2)' ``` The first output is correct, the second is not: the setting was ignored. Another example: ``` >>> sstr(Limit(x, x, S(1)/2), sympy_integers=True) 'Limit(x, x, 1/2)' ``` instead of the expected `Limit(x, x, S(1)/2)`. This also affects code generation: ``` >>> python(Eq(x, y)) 'e = Eq(x, y)' ``` instead of the expected `x = Symbol('x')\ny = Symbol('y')\ne = Eq(x, y)`. (Strangely, this behavior is asserted by a test.) A fix is forthcoming.

>>> `u01` sympy/printing/str.py (line 88)
```
-         return '%s(%s)' % (expr.func, expr.arg)

+         return '%s(%s)' % (self._print(expr.func), self._print(expr.arg))

```
`u02` sympy/printing/str.py (line 143)
```
-         return '(%s, %s)' % (expr.expr, expr.cond)

+         return '(%s, %s)' % (self._print(expr.expr), self._print(expr.cond))

```
`u03` sympy/printing/str.py (line 206)
```
-             return "Lambda(%s, %s)" % (args.args[0], expr)

+             return "Lambda(%s, %s)" % (self._print(args.args[0]), self._print(expr))

```
`u04` sympy/printing/str.py (line 209)
```
-             return "Lambda((%s), %s)" % (arg_string, expr)

+             return "Lambda((%s), %s)" % (arg_string, self._print(expr))

```
[W] `u05` sympy/printing/str.py (line 218)
```
-             return "Limit(%s, %s, %s)" % (e, z, z0)

+             return "Limit(%s, %s, %s)" % (self._print(e), self._print(z), self._print(z0))

```
`u06` sympy/printing/str.py (line 220)
```
-             return "Limit(%s, %s, %s, dir='%s')" % (e, z, z0, dir)

+             return "Limit(%s, %s, %s, dir='%s')" % (self._print(e), self._print(z), self._print(z0), dir)

```
`u07` sympy/printing/str.py (line 239)
```
-             + '[%s, %s]' % (expr.i, expr.j)

+             + '[%s, %s]' % (self._print(expr.i), self._print(expr.j))

```
`u08` sympy/printing/str.py (line 343)
```
-         return "Normal(%s, %s)" % (expr.mu, expr.sigma)

+         return "Normal(%s, %s)" % (self._print(expr.mu), self._print(expr.sigma))

```
`u09` sympy/printing/str.py (line 401)
```
-         p = ['    %s' % str(a) for a in expr.args]

+         p = ['    %s' % self._print(a) for a in expr.args]

```
[W] `u10` sympy/printing/str.py (line 632)
```
-             return '%s(%s, %s)' % (charmap[expr.rel_op], expr.lhs, expr.rhs)

+             return '%s(%s, %s)' % (charmap[expr.rel_op], self._print(expr.lhs), self._print(expr.rhs))

```
`u11` sympy/printing/str.py (line 724)
```
-         return "Uniform(%s, %s)" % (expr.a, expr.b)

+         return "Uniform(%s, %s)" % (self._print(expr.a), self._print(expr.b))

```

## Item 122  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u06` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u07` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         return not self == other

```
`u08` sympy/core/numbers.py (line 1286)
```
-             return other.__le__(self)

+             return other.__lt__(self)

```
`u09` sympy/core/numbers.py (line 1300)
```
-             return other.__lt__(self)

+             return other.__le__(self)

```
`u10` sympy/core/numbers.py (line 1314)
```
-             return other.__ge__(self)

+             return other.__gt__(self)

```
`u11` sympy/core/numbers.py (line 1328)
```
-             return other.__gt__(self)

+             return other.__ge__(self)

```
[W] `u12` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         return not self == other

```
`u14` sympy/core/numbers.py (line 1744)
```
-             return other.__le__(self)

+             return other.__lt__(self)

```
>>> `u15` sympy/core/numbers.py (line 1762)
```
-             return other.__lt__(self)

+             return other.__le__(self)

```
`u16` sympy/core/numbers.py (line 1780)
```
-             return other.__ge__(self)

+             return other.__gt__(self)

```
`u17` sympy/core/numbers.py (line 1799)
```
-             return other.__gt__(self)

+             return other.__ge__(self)

```
[W] `u18` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         return not self == other

```
`u19` sympy/core/numbers.py (line 3341)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
`u20` sympy/core/numbers.py (line 3350)
```
-         return not self.__eq__(other)

+         return not self == other

```
(other omitted units, not shown: u03 sympy/core/basic.py; u04 sympy/core/exprtools.py; u05 sympy/core/exprtools.py; u21 sympy/geometry/entity.py; u22 sympy/physics/optics/medium.py; u23 sympy/physics/optics/medium.py; u24 sympy/physics/vector/dyadic.py; u25 sympy/physics/vector/frame.py; u26 sympy/physics/vector/vector.py; u27 sympy/polys/agca/modules.py; u28 sympy/polys/domains/domain.py; u29 sympy/polys/domains/expressiondomain.py; u30 sympy/polys/domains/pythonrational.py; u31 sympy/polys/domains/quotientring.py; u32 sympy/polys/fields.py; u33 sympy/polys/fields.py; u34 sympy/polys/monomials.py; u35 sympy/polys/polyclasses)

## Item 123  (sympy__sympy-13031)

**Issue:** Behavior of Matrix hstack and vstack changed in sympy 1.1 In sympy 1.0: ``` import sympy as sy M1 = sy.Matrix.zeros(0, 0) M2 = sy.Matrix.zeros(0, 1) M3 = sy.Matrix.zeros(0, 2) M4 = sy.Matrix.zeros(0, 3) sy.Matrix.hstack(M1, M2, M3, M4).shape ``` returns `(0, 6)` Now, same in sympy 1.1: ``` import sympy as sy M1 = sy.Matrix.zeros(0, 0) M2 = sy.Matrix.zeros(0, 1) M3 = sy.Matrix.zeros(0, 2) M4 = sy.Matrix.zeros(0, 3) sy.Matrix.hstack(M1, M2, M3, M4).shape ``` returns `(0, 3) ` whereas: ``` import sympy as sy M1 = sy.Matrix.zeros(1, 0) M2 = sy.Matrix.zeros(1, 1) M3 = sy.Matrix.zeros(1, 2) M4 = sy.Matrix.zeros(1, 3) sy.Matrix.hstack(M1, M2, M3, M4).shape ``` returns `(1, 6) `

[W] `u05` sympy/matrices/sparse.py (line 987)
```
-         if not self:

-             return type(self)(other)

+         # A null matrix can always be stacked (see  #10770)

+         if self.rows == 0 and self.cols != other.cols:

+             return self._new(0, other.cols, {}).col_join(other)

  ... (1 more lines)
```
[W] `u06` sympy/matrices/sparse.py (line 1193)
```
-         if not self:

-             return type(self)(other)

+         # A null matrix can always be stacked (see  #10770)

+         if self.cols == 0 and self.rows != other.rows:

+             return self._new(other.rows, 0, {}).row_join(other)

  ... (1 more lines)
```
>>> `u07` sympy/plotting/plot.py (line 27)
```
- from collections import Callable

+ from collections.abc import Callable

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u03 sympy/matrices/matrices.py; u04 sympy/matrices/sparse.py)

## Item 124  (sympy__sympy-16597)

**Issue:** a.is_even does not imply a.is_finite I'm not sure what the right answer is here: ```julia In [1]: m = Symbol('m', even=True) In [2]: m.is_finite In [3]: print(m.is_finite) None ``` I would expect that a number should be finite before it can be even.

`u05` sympy/assumptions/ask_generated.py (line 27)
```
+         Q.finite | ~Q.algebraic,

+         Q.finite | ~Q.irrational,

+         Q.finite | ~Q.rational,

+         Q.finite | ~Q.transcendental,

```
`u06` sympy/assumptions/ask_generated.py (line 72)
```
-         Q.algebraic | Q.transcendental | ~Q.complex,

```
`u07` sympy/assumptions/ask_generated.py (line 75)
```
-         Q.irrational | Q.rational | ~Q.real,

```
`u08` sympy/assumptions/ask_generated.py (line 84)
```
-         Q.composite | Q.prime | ~Q.integer | ~Q.positive

+         Q.algebraic | Q.transcendental | ~Q.complex | ~Q.finite,

+         Q.composite | Q.prime | ~Q.integer | ~Q.positive,

+         Q.irrational | Q.rational | ~Q.finite | ~Q.real

```
`u09` sympy/assumptions/ask_generated.py (line 91)
```
-         Q.algebraic: set([Q.algebraic, Q.complex]),

+         Q.algebraic: set([Q.algebraic, Q.complex, Q.finite]),

```
`u10` sympy/assumptions/ask_generated.py (line 100)
```
-         Q.hermitian, Q.integer, Q.rational, Q.real]),

+         Q.finite, Q.hermitian, Q.integer, Q.rational, Q.real]),

```
`u11` sympy/assumptions/ask_generated.py (line 107)
```
-         Q.integer: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.rational, Q.real]),

+         Q.integer: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.integer, Q.rational, Q.real]),

```
`u12` sympy/assumptions/ask_generated.py (line 112)
```
-         Q.irrational: set([Q.complex, Q.extended_real, Q.hermitian,

+         Q.irrational: set([Q.complex, Q.extended_real, Q.finite, Q.hermitian,

```
`u13` sympy/assumptions/ask_generated.py (line 125)
```
-         Q.odd: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.nonzero, Q.odd, Q.rational, Q.real]),

+         Q.odd: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.integer, Q.nonzero, Q.odd, Q.rational, Q.real]),

```
>>> `u14` sympy/assumptions/ask_generated.py (line 133)
```
-         Q.prime: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.integer, Q.nonnegative, Q.nonzero, Q.positive, Q.prime,

-         Q.rational, Q.real]),

-         Q.rational: set([Q.algebraic, Q.complex, Q.extended_real, Q.hermitian,

-         Q.rational, Q.real]),

+         Q.prime: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.integer, Q.nonnegative, Q.nonzero, Q.positive,

+         Q.prime, Q.rational, Q.real]),

+         Q.rational: set([Q.algebraic, Q.complex, Q.extended_real, Q.finite,

+         Q.hermitian, Q.rational, Q.real]),

```
`u15` sympy/assumptions/ask_generated.py (line 143)
```
-         Q.transcendental: set([Q.complex, Q.transcendental]),

+         Q.transcendental: set([Q.complex, Q.finite, Q.transcendental]),

```
`u16` sympy/assumptions/ask_generated.py (line 150)
```
-         Q.hermitian, Q.integer, Q.nonnegative, Q.nonpositive,

-         Q.rational, Q.real, Q.zero]),

+         Q.finite, Q.hermitian, Q.integer, Q.nonnegative,

+         Q.nonpositive, Q.rational, Q.real, Q.zero]),

```
[W] `u18` sympy/core/assumptions.py (line 167)
```
-     'algebraic      ->  complex',

+     'algebraic      ->  complex & finite',

```
[W] `u19` sympy/core/assumptions.py (line 178)
```
-     'transcendental ==  complex & !algebraic',

+     'transcendental ==  complex & !algebraic & finite',

```
[W] `u20` sympy/core/assumptions.py (line 193)
```
-     'irrational     ==  real & !rational',

+     'irrational     ==  real & !rational & finite',

```
(other omitted units, not shown: u01 sympy/assumptions/ask.py; u02 sympy/assumptions/ask.py; u03 sympy/assumptions/ask.py; u04 sympy/assumptions/ask.py; u17 sympy/core/assumptions.py; u21 sympy/core/power.py; u22 sympy/core/power.py; u23 sympy/printing/tree.py; u24 sympy/printing/tree.py; u25 sympy/printing/tree.py; u26 sympy/printing/tree.py; u27 sympy/tensor/indexed.py)

## Item 125  (django__django-14631)

**Issue:** BaseForm's _clean_fields() and changed_data should access values via BoundField Description (last modified by Chris Jerdonek) While working on #32917, I noticed that ​BaseForm._clean_fields() and ​BaseForm.changed_data don't currently access their values through a BoundField object. It would be better for consistency if they did, and to reduce the number of code paths. One consequence of the current code is that form._clean_fields() can return a different value from form[name].initial when they should be the same. This case is almost, but not quite, covered by ​test_datetime_clean_initial_callable_disabled() (the test can be adjusted to cover this case). As part of this ticket and in line with accessing data through the BoundField objects, I noticed that the code would also be simpler if the per-field logic of changed_data() were moved into a method of the BoundField class. It could be c

[W] `u03` django/forms/forms.py (line 390)
```
+             bf = self[name]

```
[W] `u04` django/forms/forms.py (line 391)
```
-                 value = self.get_initial_for_field(field, name)

+                 value = bf.initial

```
>>> `u05` django/forms/forms.py (line 393)
```
-                 value = self._field_data_value(field, self.add_prefix(name))

+                 value = bf.data

```
`u06` django/forms/forms.py (line 396)
```
-                     initial = self.get_initial_for_field(field, name)

-                     value = field.clean(value, initial)

+                     value = field.clean(value, bf.initial)

```
`u07` django/forms/forms.py (line 438)
```
-         data = []

-         for name, field in self.fields.items():

-             data_value = self._field_data_value(field, self.add_prefix(name))

-             if not field.show_hidden_initial:

-                 # Use the BoundField's initial as this is the value passed to

  ... (17 more lines)
```
(other omitted units, not shown: u01 django/forms/boundfield.py; u02 django/forms/boundfield.py)

## Item 126  (sympy__sympy-15017)

**Issue:** `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).size 1 ``` This was tested in sympy 1.2-rc1 running in Python 3.6.6 `len` of rank-0 arrays returns 0 `sympy.tensor.array.NDimArray.__len__` always returns zero for rank-0 arrays (scalars). I believe the correct value should be one, which is the number of elements of the iterator and the observed behaviour in numpy. ```python >>> import sympy >>> a = sympy.Array(3) >>> len(a) 0 >>> len(list(a)) 1 ``` In numpy we have the following: ```python >>> import numpy >>> numpy.asarray(1).si

[W] `u01` sympy/tensor/array/dense_ndim_array.py (line 151)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u02` sympy/tensor/array/dense_ndim_array.py (line 176)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
`u03` sympy/tensor/array/sparse_ndim_array.py (line 132)
```
-         loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```
>>> `u04` sympy/tensor/array/sparse_ndim_array.py (line 169)
```
-         self._loop_size = functools.reduce(lambda x,y: x*y, shape) if shape else 0

+         self._loop_size = functools.reduce(lambda x,y: x*y, shape, 1)

```

## Item 127  (django__django-12209)

**Issue:** Change in behaviour when saving a model instance with an explcit pk value if the pk field has a default Description (last modified by Reupen Shah) Consider the following model: from uuid import uuid4 from django.db import models class Sample(models.Model): id = models.UUIDField(primary_key=True, default=uuid4) name = models.CharField(blank=True, max_length=100) In Django 2.2 and earlier, the following commands would result in an INSERT followed by an UPDATE: s0 = Sample.objects.create() s1 = Sample(pk=s0.pk, name='Test 1') s1.save() However, in Django 3.0, this results in two INSERTs (naturally the second one fails). The behaviour also changes if default=uuid4 is removed from the id field. This seems related to https://code.djangoproject.com/ticket/29260. The change in behaviour also has the side effect of changing the behaviour of the loaddata management command when the fixture contain

[W] `u01` django/db/models/base.py (line 401)
```
+     # Track if the pk was explicitly set by the user (not auto-generated from default)

+     pk_explicitly_set = False

```
[W] `u02` django/db/models/base.py (line 467)
```
+                         # Track if the pk was explicitly set by the user

+                         if field.primary_key:

+                             self._state.pk_explicitly_set = True

```
`u03` django/db/models/base.py (line 496)
```
+                         # Track if 'pk' was explicitly set

+                         if prop == 'pk':

+                             self._state.pk_explicitly_set = True

```
`u04` django/db/models/base.py (line 842)
```
-         if pk_val is None:

-             pk_val = meta.pk.get_pk_value_on_save(self)

-             setattr(self, meta.pk.attname, pk_val)

```
>>> `u05` django/db/models/base.py (line 846)
```
-         if not pk_set and (force_update or update_fields):

-             raise ValueError("Cannot force an update in save() with no primary key.")

-         updated = False

```
`u06` django/db/models/base.py (line 850)
```
+         # Only do this if the pk was not explicitly set by the user (i.e.,

+         # it was auto-generated from the default).

```
[W] `u07` django/db/models/base.py (line 853)
```
+             not self._state.pk_explicitly_set and

```
`u08` django/db/models/base.py (line 857)
```
+         if pk_val is None:

+             pk_val = meta.pk.get_pk_value_on_save(self)

+             setattr(self, meta.pk.attname, pk_val)

+         pk_set = pk_val is not None

+         if not pk_set and (force_update or update_fields):

  ... (2 more lines)
```

## Item 128  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u03` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u04` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u09` sympy/core/numbers.py (line 699)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u10` sympy/core/numbers.py (line 707)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u11` sympy/core/numbers.py (line 715)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u12` sympy/core/numbers.py (line 722)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u14` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u15` sympy/core/numbers.py (line 1284)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u16` sympy/core/numbers.py (line 1298)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u17` sympy/core/numbers.py (line 1312)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u18` sympy/core/numbers.py (line 1326)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u19` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u20` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u21` sympy/core/numbers.py (line 1742)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u22` sympy/core/numbers.py (line 1760)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u23` sympy/core/numbers.py (line 1778)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u24` sympy/core/numbers.py (line 1796)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u25` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u26` sympy/core/numbers.py (line 2120)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u27` sympy/core/numbers.py (line 2129)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u28` sympy/core/numbers.py (line 2138)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u29` sympy/core/numbers.py (line 2147)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u30` sympy/core/numbers.py (line 2842)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u31` sympy/core/numbers.py (line 2851)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
>>> `u32` sympy/core/numbers.py (line 2865)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u33` sympy/core/numbers.py (line 2879)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u34` sympy/core/numbers.py (line 3063)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u35` sympy/core/numbers.py (line 3077)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u36` sympy/core/numbers.py (line 3086)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u37` sympy/core/numbers.py (line 3095)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u38` sympy/core/numbers.py (line 3341)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented  # allow reflected comparison with unknown type

```
[W] `u39` sympy/core/numbers.py (line 3350)
```
-         return not self.__eq__(other)

+         eq = self.__eq__(other)

+         if eq is NotImplemented:

+             return NotImplemented

+         return not eq

```
`u40` sympy/core/numbers.py (line 3356)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u41` sympy/core/numbers.py (line 3377)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u42` sympy/core/numbers.py (line 3390)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u43` sympy/core/numbers.py (line 3401)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u05 sympy/core/expr.py; u06 sympy/core/expr.py; u07 sympy/core/expr.py; u08 sympy/core/expr.py; u44 sympy/plotting/plot.py; u45 sympy/sets/sets.py; u46 sympy/sets/sets.py; u47 sympy/sets/sets.py; u48 sympy/sets/sets.py)

## Item 129  (django__django-15128)

**Issue:** Query.change_aliases raises an AssertionError Description Python Version: 3.9.2 Django Version: 2.2.24, 3.2.9 (reproduced using two different versions) Code to Reproduce # models.py from django.db import models class Foo(models.Model): qux = models.ForeignKey("app.Qux", on_delete=models.CASCADE, related_name="foos") class Bar(models.Model): foo = models.ForeignKey("app.Foo", on_delete=models.CASCADE, related_name="bars") another_foo = models.ForeignKey("app.Foo", on_delete=models.CASCADE, related_name="other_bars") baz = models.ForeignKey("app.Baz", on_delete=models.CASCADE, related_name="bars") class Baz(models.Model): pass class Qux(models.Model): bazes = models.ManyToManyField("app.Baz", related_name="quxes") # Failing tests from django.db.models import Q from bug.app.models import Foo, Qux qux = Qux.objects.create() qs1 = qux.foos.all() qs2 = Foo.objects.filter( Q(bars__baz__in=qux.b

[W] `u01` django/db/models/sql/query.py (line 574)
```
+         # If lhs and rhs shares the same alias prefix, it is possible to have

+         # conflicting alias changes like T4 -> T5, T5 -> T6, which might end up

+         # as T4 -> T6 while combining two querysets. To prevent this, change an

+         # alias prefix of the rhs and update current aliases accordingly,

+         # except if the alias is the base table since it must be present in the

  ... (4 more lines)
```
`u02` django/db/models/sql/query.py (line 591)
```
-         # Base table must be present in the query - this is the same

-         # table on both sides.

-         self.get_initial_alias()

```
>>> `u03` django/db/models/sql/query.py (line 848)
```
+         # If keys and values of change_map were to intersect, an alias might be

+         # updated twice (e.g. T4 -> T5, T5 -> T6, so also T4 -> T6) depending

+         # on their order in change_map.

```
[W] `u04` django/db/models/sql/query.py (line 881)
```
-     def bump_prefix(self, outer_query):

+     def bump_prefix(self, other_query, exclude=None):

```
`u05` django/db/models/sql/query.py (line 884)
```
-         that the outer query's aliases and this query's aliases will not

+         that the other query's aliases and this query's aliases will not

```
`u06` django/db/models/sql/query.py (line 886)
```
-         after this call.

+         after this call. To prevent changing aliases use the exclude parameter.

```
[W] `u07` django/db/models/sql/query.py (line 906)
```
-         if self.alias_prefix != outer_query.alias_prefix:

+         if self.alias_prefix != other_query.alias_prefix:

```
[W] `u08` django/db/models/sql/query.py (line 924)
```
-         outer_query.subq_aliases = outer_query.subq_aliases.union(self.subq_aliases)

+         other_query.subq_aliases = other_query.subq_aliases.union(self.subq_aliases)

+         if exclude is None:

+             exclude = {}

```
[W] `u09` django/db/models/sql/query.py (line 928)
```
+             if alias not in exclude

```

## Item 130  (django__django-14631)

**Issue:** BaseForm's _clean_fields() and changed_data should access values via BoundField Description (last modified by Chris Jerdonek) While working on #32917, I noticed that ​BaseForm._clean_fields() and ​BaseForm.changed_data don't currently access their values through a BoundField object. It would be better for consistency if they did, and to reduce the number of code paths. One consequence of the current code is that form._clean_fields() can return a different value from form[name].initial when they should be the same. This case is almost, but not quite, covered by ​test_datetime_clean_initial_callable_disabled() (the test can be adjusted to cover this case). As part of this ticket and in line with accessing data through the BoundField objects, I noticed that the code would also be simpler if the per-field logic of changed_data() were moved into a method of the BoundField class. It could be c

`u01` django/forms/boundfield.py (line 3)
```
+ from django.core.exceptions import ValidationError

```
`u02` django/forms/boundfield.py (line 230)
```
+     def _did_change(self):

+         field = self.field

+         if not field.show_hidden_initial:

+             initial_value = self.initial

+         else:

  ... (12 more lines)
```
[W] `u03` django/forms/forms.py (line 169)
```
+     def _bound_items(self):

+         """Return a list of BoundField/name tuples, in the order in which

+         the fields were defined."""

+         for name in self.fields:

+             yield name, self[name]

  ... (1 more lines)
```
[W] `u04` django/forms/forms.py (line 389)
```
-         for name, field in self.fields.items():

-             if field.disabled:

-                 value = self.get_initial_for_field(field, name)

-             else:

-                 value = self._field_data_value(field, self.add_prefix(name))

  ... (3 more lines)
```
>>> `u05` django/forms/forms.py (line 396)
```
-                     initial = self.get_initial_for_field(field, name)

-                     value = field.clean(value, initial)

+                     value = field.clean(value, bf.initial)

```
`u06` django/forms/forms.py (line 438)
```
-         data = []

-         for name, field in self.fields.items():

-             data_value = self._field_data_value(field, self.add_prefix(name))

-             if not field.show_hidden_initial:

-                 # Use the BoundField's initial as this is the value passed to

  ... (17 more lines)
```

## Item 131  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u06` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u07` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u12` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u18` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         return not self == other

```
`u35` sympy/polys/polyclasses.py (line 1002)
```
-         return not f.__eq__(g)

+         return not f == g

```
`u36` sympy/polys/polyclasses.py (line 1006)
```
-             return f.__eq__(g)

+             return f == g

```
`u37` sympy/polys/polyclasses.py (line 1020)
```
-         return F.__lt__(G)

+         return F < G

```
`u38` sympy/polys/polyclasses.py (line 1024)
```
-         return F.__le__(G)

+         return F <= G

```
`u39` sympy/polys/polyclasses.py (line 1028)
```
-         return F.__gt__(G)

+         return F > G

```
>>> `u40` sympy/polys/polyclasses.py (line 1032)
```
-         return F.__ge__(G)

+         return F >= G

```
`u41` sympy/polys/polyclasses.py (line 1467)
```
-         return F.__lt__(G)

+         return F < G

```
`u42` sympy/polys/polyclasses.py (line 1471)
```
-         return F.__le__(G)

+         return F <= G

```
`u43` sympy/polys/polyclasses.py (line 1475)
```
-         return F.__gt__(G)

+         return F > G

```
`u44` sympy/polys/polyclasses.py (line 1479)
```
-         return F.__ge__(G)

+         return F >= G

```
`u45` sympy/polys/polyclasses.py (line 1732)
```
-         return F.__lt__(G)

+         return F < G

```
`u46` sympy/polys/polyclasses.py (line 1736)
```
-         return F.__le__(G)

+         return F <= G

```
`u47` sympy/polys/polyclasses.py (line 1740)
```
-         return F.__gt__(G)

+         return F > G

```
`u48` sympy/polys/polyclasses.py (line 1744)
```
-         return F.__ge__(G)

+         return F >= G

```
(other omitted units, not shown: u03 sympy/core/basic.py; u04 sympy/core/exprtools.py; u05 sympy/core/exprtools.py; u08 sympy/core/numbers.py; u09 sympy/core/numbers.py; u10 sympy/core/numbers.py; u11 sympy/core/numbers.py; u14 sympy/core/numbers.py; u15 sympy/core/numbers.py; u16 sympy/core/numbers.py; u17 sympy/core/numbers.py; u19 sympy/core/numbers.py; u20 sympy/core/numbers.py; u21 sympy/geometry/entity.py; u22 sympy/physics/optics/medium.py; u23 sympy/physics/optics/medium.py; u24 sympy/physics/vector/dyadic.py; u25 sympy/physics/vector/frame.py; u26 sympy/physics/vector/vector.py; u27 sympy/polys/agca/modules.py; u28 s)

## Item 132  (sympy__sympy-13877)

**Issue:** Matrix determinant raises Invalid NaN comparison with particular symbolic entries >>> from sympy import * >>> from sympy.abc import a >>> f = lambda n: det(Matrix([[i + a*j for i in range(n)] for j in range(n)])) >>> f(1) 0 >>> f(2) -a >>> f(3) 2*a*(a + 2) + 2*a*(2*a + 1) - 3*a*(2*a + 2) >>> f(4) 0 >>> f(5) nan >>> f(6) Traceback (most recent call last): File "<pyshell#4>", line 1, in <module> f(6) File "<pyshell#2>", line 1, in <lambda> f = lambda n: det(Matrix([[i + a*j for i in range(n)] for j in range(n)])) File "C:\Users\E\AppData\Local\Programs\Python\Python36\lib\site-packages\sympy\matrices\expressions\determinant.py", line 53, in det return Determinant(matexpr).doit() File "C:\Users\E\AppData\Local\Programs\Python\Python36\lib\site-packages\sympy\matrices\expressions\determinant.py", line 37, in doit return self.arg._eval_determinant() File "C:\Users\E\AppData\Local\Programs\Pyt

[W] `u07` sympy/matrices/matrices.py (line 210)
```
-                     cancel(ret)

+                     ret = cancel(ret)

```
>>> `u16` sympy/tensor/array/ndim_array.py (line 106)
```
-         if isinstance(value, (collections.Iterable, MatrixBase, NDimArray)):

+         if isinstance(value, (collections.abc.Iterable, MatrixBase, NDimArray)):

```
`u17` sympy/tensor/array/ndim_array.py (line 112)
```
-             if not isinstance(pointer, collections.Iterable):

+             if not isinstance(pointer, collections.abc.Iterable):

```
`u18` sympy/tensor/array/ndim_array.py (line 137)
```
-         elif shape is None and isinstance(iterable, collections.Iterable):

+         elif shape is None and isinstance(iterable, collections.abc.Iterable):

```
`u19` sympy/tensor/array/ndim_array.py (line 232)
```
-         if isinstance(arg, (collections.Iterable, Tuple, MatrixCommon, NDimArray)):

+         if isinstance(arg, (collections.abc.Iterable, Tuple, MatrixCommon, NDimArray)):

```
`u20` sympy/tensor/array/ndim_array.py (line 329)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
`u21` sympy/tensor/array/ndim_array.py (line 338)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
`u22` sympy/tensor/array/ndim_array.py (line 347)
```
-         if isinstance(other, (collections.Iterable,NDimArray, MatrixBase)):

+         if isinstance(other, (collections.abc.Iterable,NDimArray, MatrixBase)):

```
(other omitted units, not shown: u01 sympy/core/basic.py; u02 sympy/core/containers.py; u03 sympy/core/function.py; u04 sympy/core/function.py; u05 sympy/matrices/common.py; u06 sympy/matrices/common.py; u08 sympy/matrices/matrices.py; u09 sympy/matrices/sparse.py; u10 sympy/physics/mechanics/linearize.py; u11 sympy/physics/units/util.py; u12 sympy/plotting/plot.py; u13 sympy/printing/conventions.py; u14 sympy/tensor/array/arrayop.py; u15 sympy/tensor/array/arrayop.py; u23 sympy/tensor/functions.py; u24 sympy/tensor/indexed.py; u25 sympy/tensor/indexed.py; u26 sympy/vector/coordsysrect.py)

## Item 133  (django__django-15161)

**Issue:** Use simplified paths for deconstruct of expressions Description Previously F() deconstructed to: django.db.models.expressions.F(). But since it can also be imported from django.db.models, ​PR #14047 changed it to deconstruct to django.db.models.F(). This simplifies generated migration code where it will be referenced only as from django.db import models / models.F(). As Mariusz pointed out on the PR, the same technique can be applied to other expressions, further simplifying generated migrations.

`u01` django/db/models/expressions.py (line 392)
```
- @deconstructible

+ @deconstructible(path='django.db.models.Expression')

```
`u02` django/db/models/expressions.py (line 641)
```
+ @deconstructible(path='django.db.models.OuterRef')

```
[W] `u03` django/db/models/expressions.py (line 653)
```
+ @deconstructible(path='django.db.models.Func')

```
[W] `u04` django/db/models/expressions.py (line 733)
```
+ @deconstructible(path='django.db.models.Value')

```
>>> `u05` django/db/models/expressions.py (line 914)
```
+ @deconstructible(path='django.db.models.ExpressionList')

```
[W] `u06` django/db/models/expressions.py (line 955)
```
+ @deconstructible(path='django.db.models.ExpressionWrapper')

```
[W] `u07` django/db/models/expressions.py (line 987)
```
+ @deconstructible(path='django.db.models.When')

```
[W] `u08` django/db/models/expressions.py (line 1054)
```
+ @deconstructible(path='django.db.models.Case')

```
[W] `u09` django/db/models/expressions.py (line 1227)
```
+ @deconstructible(path='django.db.models.OrderBy')

```
`u10` django/db/models/expressions.py (line 1309)
```
+ @deconstructible(path='django.db.models.Window')

```
`u11` django/db/models/expressions.py (line 1414)
```
+ @deconstructible(path='django.db.models.WindowFrame')

```
`u12` django/db/models/expressions.py (line 1473)
```
+ @deconstructible(path='django.db.models.RowRange')

```
`u13` django/db/models/expressions.py (line 1480)
```
+ @deconstructible(path='django.db.models.ValueRange')

```

## Item 134  (sympy__sympy-16792)

**Issue:** autowrap with cython backend fails when array arguments do not appear in wrapped expr When using the cython backend for autowrap, it appears that the code is not correctly generated when the function in question has array arguments that do not appear in the final expression. A minimal counterexample is: ```python from sympy.utilities.autowrap import autowrap from sympy import MatrixSymbol import numpy as np x = MatrixSymbol('x', 2, 1) expr = 1.0 f = autowrap(expr, args=(x,), backend='cython') f(np.array([[1.0, 2.0]])) ``` This should of course return `1.0` but instead fails with: ```python TypeError: only size-1 arrays can be converted to Python scalars ``` A little inspection reveals that this is because the corresponding C function is generated with an incorrect signature: ```C double autofunc(double x) { double autofunc_result; autofunc_result = 1.0; return autofunc_result; } ``` (`x`

[W] `u01` sympy/utilities/codegen.py (line 697)
```
+ 

+         # helper to get dimensions for data for array-like args

+         def dimensions(s):

+             return [(S.Zero, dim - 1) for dim in s.shape]

+ 

```
>>> `u02` sympy/utilities/codegen.py (line 705)
```
-                 dims = []

```
`u03` sympy/utilities/codegen.py (line 707)
```
-                 for dim in array.shape:

-                     dims.append((S.Zero, dim - 1))

-                 metadata = {'dimensions': dims}

+                 metadata = {'dimensions': dimensions(array)}

```
[W] `u04` sympy/utilities/codegen.py (line 741)
```
-                     new_args.append(InputArgument(symbol))

+                     if isinstance(symbol, (IndexedBase, MatrixSymbol)):

+                         metadata = {'dimensions': dimensions(symbol)}

+                     else:

+                         metadata = {}

  ... (1 more lines)
```

## Item 135  (django__django-13810)

**Issue:** MiddlewareNotUsed leaves undesired side effects when loading middleware in ASGI context Description I experienced strange issues when working with ​ASGI , ​django-debug-toolbar and my own small middleware. It was hard problem to debug, I uploaded an example project here: ​https://github.com/hbielenia/asgi-djangotoolbar-bug (the name is misleading - I initially thought it's a bug with django-debug-toolbar). The SESSION_FILE_PATH setting is intentionally broken to cause a 500 error. When starting the application and accessing /admin (any location really, but I wanted to leave it at a minimum and didn't add any views) it gives TypeError: object HttpResponse can't be used in 'await' expression. Commenting out asgi_djangotoolbar_bug.middleware.DummyMiddleware fixes the issue (in that I receive a 500 ImproperlyConfigured exception). I'm not sure about the overall role of django-debug-toolbar h

>>> `u01` django/core/handlers/base.py (line 51)
```
+             # Save the current handler state before attempting to adapt it

+             # for this middleware. If MiddlewareNotUsed is raised, we need

+             # to restore these values to avoid "poisoning" the middleware chain.

+             old_handler = handler

+             old_handler_is_async = handler_is_async

```
[W] `u02` django/core/handlers/base.py (line 57)
```
+                 handler_is_async = middleware_is_async

```
`u03` django/core/handlers/base.py (line 64)
```
+                 # Restore the handler state before continuing to the next middleware

+                 handler = old_handler

+                 handler_is_async = old_handler_is_async

```

## Item 136  (django__django-11138)

**Issue:** TIME_ZONE value in DATABASES settings is not used when making dates timezone-aware on MySQL, SQLite, and Oracle. Description (last modified by Victor Talpaert) (We assume the mysql backends) I can set TIME_ZONE several times in settings.py, one for the global django app, and one for each database (see ​https://docs.djangoproject.com/en/1.11/ref/settings/#time-zone (ref1)) Typical usage would be for a legacy database where datetimes are not stored in UTC. No date lookup Querying my database takes this setting into account, e.g. : In settings.py USE_TZ = True TIME_ZONE = 'Europe/Paris' # tz1 DATABASES = { 'legacy': { 'ENGINE': 'django.db.backends.mysql', 'OPTIONS': { 'read_default_file': '....cnf', }, 'TIME_ZONE': 'Europe/Paris', # tz2 }, 'default' : { 'ENGINE': 'django.db.backends.mysql', 'OPTIONS': { 'read_default_file': '....cnf', }, } } In the manage.py shell >>> dt = timezone.make_awa

>>> `u01` django/db/backends/mysql/operations.py (line 71)
```
-         if settings.USE_TZ:

-             field_name = "CONVERT_TZ(%s, 'UTC', '%s')" % (field_name, tzname)

+         if settings.USE_TZ and tzname:

+             db_tz = self.connection.timezone_name

+             if db_tz != tzname:

+                 field_name = "CONVERT_TZ(%s, '%s', '%s')" % (field_name, db_tz, tzname)

```
[W] `u03` django/db/backends/sqlite3/base.py (line 197)
```
-         conn.create_function("django_datetime_cast_date", 2, _sqlite_datetime_cast_date)

-         conn.create_function("django_datetime_cast_time", 2, _sqlite_datetime_cast_time)

-         conn.create_function("django_datetime_extract", 3, _sqlite_datetime_extract)

-         conn.create_function("django_datetime_trunc", 3, _sqlite_datetime_trunc)

+         conn.create_function("django_datetime_cast_date", 3, _sqlite_datetime_cast_date)

  ... (3 more lines)
```
[W] `u04` django/db/backends/sqlite3/base.py (line 400)
```
- def _sqlite_datetime_parse(dt, tzname=None):

+ def _sqlite_datetime_parse(dt, tzname=None, conn_tzname=None):

```
[W] `u05` django/db/backends/sqlite3/base.py (line 407)
```
+     if conn_tzname is not None:

+         conn_tz = pytz.timezone(conn_tzname)

+         # Interpret the datetime in the database connection's time zone

+         # instead of UTC, then convert to the target time zone.

+         if conn_tz != pytz.utc:

  ... (2 more lines)
```
[W] `u06` django/db/backends/sqlite3/base.py (line 445)
```
- def _sqlite_datetime_cast_date(dt, tzname):

-     dt = _sqlite_datetime_parse(dt, tzname)

+ def _sqlite_datetime_cast_date(dt, tzname, conn_tzname):

+     dt = _sqlite_datetime_parse(dt, tzname, conn_tzname)

```
[W] `u08` django/db/backends/sqlite3/base.py (line 459)
```
- def _sqlite_datetime_extract(lookup_type, dt, tzname=None):

-     dt = _sqlite_datetime_parse(dt, tzname)

+ def _sqlite_datetime_extract(lookup_type, dt, tzname=None, conn_tzname=None):

+     dt = _sqlite_datetime_parse(dt, tzname, conn_tzname)

```
[W] `u09` django/db/backends/sqlite3/base.py (line 475)
```
- def _sqlite_datetime_trunc(lookup_type, dt, tzname):

-     dt = _sqlite_datetime_parse(dt, tzname)

+ def _sqlite_datetime_trunc(lookup_type, dt, tzname, conn_tzname):

+     dt = _sqlite_datetime_parse(dt, tzname, conn_tzname)

```
[W] `u10` django/db/backends/sqlite3/operations.py (line 90)
```
-         return "django_datetime_cast_date(%s, %s)" % (

+         return "django_datetime_cast_date(%s, %s, %s)" % (

```
[W] `u11` django/db/backends/sqlite3/operations.py (line 92)
```
+             self._convert_tzname_to_sql(self.connection.timezone_name),

```
[W] `u14` django/db/backends/sqlite3/operations.py (line 100)
```
-         return "django_datetime_extract('%s', %s, %s)" % (

+         return "django_datetime_extract('%s', %s, %s, %s)" % (

```
[W] `u15` django/db/backends/sqlite3/operations.py (line 102)
```
+             self._convert_tzname_to_sql(self.connection.timezone_name),

```
[W] `u16` django/db/backends/sqlite3/operations.py (line 105)
```
-         return "django_datetime_trunc('%s', %s, %s)" % (

+         return "django_datetime_trunc('%s', %s, %s, %s)" % (

```
[W] `u17` django/db/backends/sqlite3/operations.py (line 107)
```
+             self._convert_tzname_to_sql(self.connection.timezone_name),

```
(other omitted units, not shown: u02 django/db/backends/oracle/operations.py; u07 django/db/backends/sqlite3/base.py; u12 django/db/backends/sqlite3/operations.py; u13 django/db/backends/sqlite3/operations.py)

## Item 137  (django__django-11532)

**Issue:** Email messages crash on non-ASCII domain when email encoding is non-unicode. Description When the computer hostname is set in unicode (in my case "正宗"), the following test fails: ​https://github.com/django/django/blob/master/tests/mail/tests.py#L368 Specifically, since the encoding is set to iso-8859-1, Python attempts to convert all of the headers to that encoding, including the Message-ID header which has been set here: ​https://github.com/django/django/blob/master/django/core/mail/message.py#L260 This is not just a problem in the tests, Django should be handling the encoding of the message properly Steps to recreate: Set hostname to non iso-8859-1 value (i.e. hostname 正宗) run the mail tests Fix: have django.core.mail.utils or django.core.mail.message convert domain name to punycode before using Test: from unittest.mock import patch from django.core.mail import EmailMessage with patch(

>>> `u01` django/core/mail/message.py (line 17)
```
- from django.core.mail.utils import DNS_NAME

+ from django.core.mail.utils import DNS_NAME, punycode

```
`u02` django/core/mail/message.py (line 259)
```
-             msg['Message-ID'] = make_msgid(domain=DNS_NAME)

+             msg['Message-ID'] = make_msgid(domain=punycode(DNS_NAME))

```
[W] `u03` django/core/mail/utils.py (line 7)
```
+ def punycode(domain):

+     """Convert a potentially-unicode domain name to an ASCII representation.

+ 

+     RFC-compliant email messages require ASCII-only header values. When the

+     system hostname contains non-ASCII characters, encode it using IDNA

  ... (17 more lines)
```
[W] `u04` django/core/mail/utils.py (line 15)
```
-             self._fqdn = socket.getfqdn()

+             self._fqdn = punycode(socket.getfqdn())

```

## Item 138  (django__django-11138)

**Issue:** TIME_ZONE value in DATABASES settings is not used when making dates timezone-aware on MySQL, SQLite, and Oracle. Description (last modified by Victor Talpaert) (We assume the mysql backends) I can set TIME_ZONE several times in settings.py, one for the global django app, and one for each database (see ​https://docs.djangoproject.com/en/1.11/ref/settings/#time-zone (ref1)) Typical usage would be for a legacy database where datetimes are not stored in UTC. No date lookup Querying my database takes this setting into account, e.g. : In settings.py USE_TZ = True TIME_ZONE = 'Europe/Paris' # tz1 DATABASES = { 'legacy': { 'ENGINE': 'django.db.backends.mysql', 'OPTIONS': { 'read_default_file': '....cnf', }, 'TIME_ZONE': 'Europe/Paris', # tz2 }, 'default' : { 'ENGINE': 'django.db.backends.mysql', 'OPTIONS': { 'read_default_file': '....cnf', }, } } In the manage.py shell >>> dt = timezone.make_awa

[W] `u03` django/db/backends/sqlite3/base.py (line 197)
```
-         conn.create_function("django_datetime_cast_date", 2, _sqlite_datetime_cast_date)

-         conn.create_function("django_datetime_cast_time", 2, _sqlite_datetime_cast_time)

-         conn.create_function("django_datetime_extract", 3, _sqlite_datetime_extract)

-         conn.create_function("django_datetime_trunc", 3, _sqlite_datetime_trunc)

+         conn.create_function("django_datetime_cast_date", 3, _sqlite_datetime_cast_date)

  ... (3 more lines)
```
[W] `u04` django/db/backends/sqlite3/base.py (line 400)
```
- def _sqlite_datetime_parse(dt, tzname=None):

+ def _sqlite_datetime_parse(dt, tzname_source=None, tzname_target=None):

```
[W] `u05` django/db/backends/sqlite3/base.py (line 407)
```
-     if tzname is not None:

-         dt = timezone.localtime(dt, pytz.timezone(tzname))

+     if tzname_source is not None and tzname_target is not None and tzname_source != tzname_target:

+         # Convert from the source timezone (database timezone) to UTC, then to the target timezone

+         dt = dt.replace(tzinfo=pytz.timezone(tzname_source))

  ... (1 more lines)
```
[W] `u06` django/db/backends/sqlite3/base.py (line 445)
```
- def _sqlite_datetime_cast_date(dt, tzname):

-     dt = _sqlite_datetime_parse(dt, tzname)

+ def _sqlite_datetime_cast_date(dt, tzname_source=None, tzname_target=None):

+     dt = _sqlite_datetime_parse(dt, tzname_source, tzname_target)

```
>>> `u07` django/db/backends/sqlite3/base.py (line 452)
```
- def _sqlite_datetime_cast_time(dt, tzname):

-     dt = _sqlite_datetime_parse(dt, tzname)

+ def _sqlite_datetime_cast_time(dt, tzname_source=None, tzname_target=None):

+     dt = _sqlite_datetime_parse(dt, tzname_source, tzname_target)

```
[W] `u08` django/db/backends/sqlite3/base.py (line 459)
```
- def _sqlite_datetime_extract(lookup_type, dt, tzname=None):

-     dt = _sqlite_datetime_parse(dt, tzname)

+ def _sqlite_datetime_extract(lookup_type, dt, tzname_source=None, tzname_target=None):

+     dt = _sqlite_datetime_parse(dt, tzname_source, tzname_target)

```
[W] `u09` django/db/backends/sqlite3/base.py (line 475)
```
- def _sqlite_datetime_trunc(lookup_type, dt, tzname):

-     dt = _sqlite_datetime_parse(dt, tzname)

+ def _sqlite_datetime_trunc(lookup_type, dt, tzname_source=None, tzname_target=None):

+     dt = _sqlite_datetime_parse(dt, tzname_source, tzname_target)

```
[W] `u10` django/db/backends/sqlite3/operations.py (line 86)
```
-     def _convert_tzname_to_sql(self, tzname):

-         return "'%s'" % tzname if settings.USE_TZ else 'NULL'

+     def _convert_tznames_to_sql(self, tzname_source, tzname_target):

+         if not settings.USE_TZ:

+             return 'NULL', 'NULL'

  ... (1 more lines)
```
[W] `u11` django/db/backends/sqlite3/operations.py (line 90)
```
-         return "django_datetime_cast_date(%s, %s)" % (

-             field_name, self._convert_tzname_to_sql(tzname),

+         tzname_source, tzname_target = self._convert_tznames_to_sql(self.connection.timezone_name, tzname)

+         return "django_datetime_cast_date(%s, %s, %s)" % (

+             field_name, tzname_source, tzname_target,

```
[W] `u12` django/db/backends/sqlite3/operations.py (line 95)
```
-         return "django_datetime_cast_time(%s, %s)" % (

-             field_name, self._convert_tzname_to_sql(tzname),

+         tzname_source, tzname_target = self._convert_tznames_to_sql(self.connection.timezone_name, tzname)

+         return "django_datetime_cast_time(%s, %s, %s)" % (

+             field_name, tzname_source, tzname_target,

```
[W] `u13` django/db/backends/sqlite3/operations.py (line 100)
```
-         return "django_datetime_extract('%s', %s, %s)" % (

-             lookup_type.lower(), field_name, self._convert_tzname_to_sql(tzname),

+         tzname_source, tzname_target = self._convert_tznames_to_sql(self.connection.timezone_name, tzname)

+         return "django_datetime_extract('%s', %s, %s, %s)" % (

+             lookup_type.lower(), field_name, tzname_source, tzname_target,

```
[W] `u14` django/db/backends/sqlite3/operations.py (line 105)
```
-         return "django_datetime_trunc('%s', %s, %s)" % (

-             lookup_type.lower(), field_name, self._convert_tzname_to_sql(tzname),

+         tzname_source, tzname_target = self._convert_tznames_to_sql(self.connection.timezone_name, tzname)

+         return "django_datetime_trunc('%s', %s, %s, %s)" % (

+             lookup_type.lower(), field_name, tzname_source, tzname_target,

```
(other omitted units, not shown: u01 django/db/backends/mysql/operations.py; u02 django/db/backends/oracle/operations.py)

## Item 139  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u06` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u07` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u12` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented

```
[W] `u13` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         return not self == other

```
[W] `u18` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         return not self == other

```
>>> `u52` sympy/polys/rings.py (line 288)
```
-         return not self.__eq__(other)

+         return not self == other

```
`u53` sympy/polys/rings.py (line 667)
```
-         return not p1.__eq__(p2)

+         return not p1 == p2

```
(other omitted units, not shown: u03 sympy/core/basic.py; u04 sympy/core/exprtools.py; u05 sympy/core/exprtools.py; u08 sympy/core/numbers.py; u09 sympy/core/numbers.py; u10 sympy/core/numbers.py; u11 sympy/core/numbers.py; u14 sympy/core/numbers.py; u15 sympy/core/numbers.py; u16 sympy/core/numbers.py; u17 sympy/core/numbers.py; u19 sympy/core/numbers.py; u20 sympy/core/numbers.py; u21 sympy/geometry/entity.py; u22 sympy/physics/optics/medium.py; u23 sympy/physics/optics/medium.py; u24 sympy/physics/vector/dyadic.py; u25 sympy/physics/vector/frame.py; u26 sympy/physics/vector/vector.py; u27 sympy/polys/agca/modules.py; u28 s)

## Item 140  (django__django-13741)

**Issue:** Set disabled prop on ReadOnlyPasswordHashField Description Currently the django.contrib.auth.forms.UserChangeForm defines a clean_password method that returns the initial password value to prevent (accidental) changes to the password value. It is also documented that custom forms for the User model need to define this method: ​https://docs.djangoproject.com/en/3.1/topics/auth/customizing/#a-full-example A while ago the forms.Field base class gained the ​disabled argument to: [disable] a form field using the disabled HTML attribute so that it won’t be editable by users. Even if a user tampers with the field’s value submitted to the server, it will be ignored in favor of the value from the form’s initial data. It seems to me that this property could be set to True be default on the ReadOnlyPasswordHashField used to display the password hash. This way the clean_password is no longer necessa

[W] `u01` django/contrib/auth/forms.py (line 58)
```
+         kwargs.setdefault('disabled', True)

```
`u02` django/contrib/auth/forms.py (line 60)
```
-     def bound_data(self, data, initial):

-         # Always return initial because the widget doesn't

-         # render an input field.

-         return initial

- 

  ... (3 more lines)
```
>>> `u03` django/contrib/auth/forms.py (line 165)
```
-     def clean_password(self):

-         # Regardless of what the user provides, return the initial value.

-         # This is done here, rather than on the field, because the

-         # field does not have access to the initial value

-         return self.initial.get('password')

- 

```

## Item 141  (sympy__sympy-19954)

**Issue:** sylow_subgroup() IndexError I use sympy 1.6.1, with numpy 1.18.5, scipy 1.4.1, under Python '3.8.5 (default, Aug 5 2020, 09:44:06) [MSC v.1916 64 bit (AMD64)]'. The code that I run as the following gives IndexError for sylow_subgroup(): from sympy.combinatorics import DihedralGroup, PermutationGroup, Permutation G = DihedralGroup(18) S2 = G.sylow_subgroup(p=2) Traceback (most recent call last): File "<input>", line 7, in <module> File "D:\anaconda38\envs\default\lib\site-packages\sympy\combinatorics\perm_groups.py", line 4370, in sylow_subgroup blocks = self.minimal_blocks() File "D:\anaconda38\envs\default\lib\site-packages\sympy\combinatorics\perm_groups.py", line 2207, in minimal_blocks del num_blocks[i], blocks[i] IndexError: list assignment index out of range The same error shows up as well when I set: G = DihedralGroup(2*25) S2 = G.sylow_subgroup(p=2)

[W] `u01` sympy/combinatorics/perm_groups.py (line 2200)
```
-                         del num_blocks[i], blocks[i]

-                         to_remove.append(rep_blocks[i])

+                         to_remove.append(i)

```
>>> `u02` sympy/combinatorics/perm_groups.py (line 2206)
```
-                 # remove non-minimal representative blocks

-                 rep_blocks = [r for r in rep_blocks if r not in to_remove]

```
[W] `u03` sympy/combinatorics/perm_groups.py (line 2209)
```
-                 if minimal and num_block not in num_blocks:

-                     blocks.append(block)

-                     num_blocks.append(num_block)

-                     rep_blocks.append(rep)

+                 if minimal:

  ... (8 more lines)
```

## Item 142  (sympy__sympy-14711)

**Issue:** vector add 0 error ```python from sympy.physics.vector import ReferenceFrame, Vector from sympy import symbols sum([N.x, (0 * N.x)]) ``` gives ``` --------------------------------------------------------------------------- TypeError Traceback (most recent call last) <ipython-input-1-0b9155eecc0e> in <module>() 2 from sympy import symbols 3 N = ReferenceFrame('N') ----> 4 sum([N.x, (0 * N.x)]) /usr/local/lib/python3.6/site-packages/sympy/physics/vector/vector.py in __add__(self, other) 59 """The add operator for Vector. """ 60 #if other == 0: return self ---> 61 other = _check_vector(other) 62 return Vector(self.args + other.args) 63 /usr/local/lib/python3.6/site-packages/sympy/physics/vector/vector.py in _check_vector(other) 708 def _check_vector(other): 709 if not isinstance(other, Vector): --> 710 raise TypeError('A Vector must be supplied') 711 return other TypeError: A Vector must be

>>> `u07` sympy/core/expr.py (line 11)
```
- from collections import defaultdict, Iterable

+ try:

+     from collections.abc import Iterable

+ except ImportError:  # pragma: no cover

+     from collections import Iterable

+ from collections import defaultdict

```
[W] `u08` sympy/physics/vector/vector.py (line 59)
```
+         if other == 0:

+             return self

```
(other omitted units, not shown: u01 sympy/assumptions/sathandlers.py; u02 sympy/core/basic.py; u03 sympy/core/compatibility.py; u04 sympy/core/compatibility.py; u05 sympy/core/containers.py; u06 sympy/core/containers.py; u09 sympy/plotting/plot.py)

## Item 143  (sympy__sympy-13647)

**Issue:** Matrix.col_insert() no longer seems to work correctly. Example: ``` In [28]: import sympy as sm In [29]: M = sm.eye(6) In [30]: M Out[30]: ⎡1 0 0 0 0 0⎤ ⎢ ⎥ ⎢0 1 0 0 0 0⎥ ⎢ ⎥ ⎢0 0 1 0 0 0⎥ ⎢ ⎥ ⎢0 0 0 1 0 0⎥ ⎢ ⎥ ⎢0 0 0 0 1 0⎥ ⎢ ⎥ ⎣0 0 0 0 0 1⎦ In [31]: V = 2 * sm.ones(6, 2) In [32]: V Out[32]: ⎡2 2⎤ ⎢ ⎥ ⎢2 2⎥ ⎢ ⎥ ⎢2 2⎥ ⎢ ⎥ ⎢2 2⎥ ⎢ ⎥ ⎢2 2⎥ ⎢ ⎥ ⎣2 2⎦ In [33]: M.col_insert(3, V) Out[33]: ⎡1 0 0 2 2 1 0 0⎤ ⎢ ⎥ ⎢0 1 0 2 2 0 1 0⎥ ⎢ ⎥ ⎢0 0 1 2 2 0 0 1⎥ ⎢ ⎥ ⎢0 0 0 2 2 0 0 0⎥ ⎢ ⎥ ⎢0 0 0 2 2 0 0 0⎥ ⎢ ⎥ ⎣0 0 0 2 2 0 0 0⎦ In [34]: sm.__version__ Out[34]: '1.1.1' ``` The 3 x 3 identify matrix to the right of the columns of twos is shifted from the bottom three rows to the top three rows. @siefkenj Do you think this has to do with your matrix refactor?

>>> `u01` sympy/__init__.py (line 44)
```
+ # Compatibility: collections ABCs were moved to collections.abc in Python 3.3+

+ # and removed from collections in Python 3.10+. SymPy historically used

+ # the old location, so we alias the names when needed.

+ import collections as _collections

+ try:

+     import collections.abc as _collections_abc

+ except ImportError:  # pragma: no cover

+     _collections_abc = _collections

+ for _name in (

+     'Mapping', 'MutableMapping', 'Iterable', 'Callable',

+     'Sequence', 'MutableSequence', 'Set', 'MutableSet',

+     'KeysView', 'ItemsView', 'ValuesView',

+ ):

+     if not hasattr(_collections, _name) and hasattr(_collections_abc, _name):

+         setattr(_collections, _name, getattr(_collections_abc, _name))

+ del _collections, _collections_abc, _name

+ 

```
[W] `u02` sympy/matrices/common.py (line 88)
```
-             return self[i, j - pos - other.cols]

+             return self[i, j - other.cols]

```

## Item 144  (django__django-14631)

**Issue:** BaseForm's _clean_fields() and changed_data should access values via BoundField Description (last modified by Chris Jerdonek) While working on #32917, I noticed that ​BaseForm._clean_fields() and ​BaseForm.changed_data don't currently access their values through a BoundField object. It would be better for consistency if they did, and to reduce the number of code paths. One consequence of the current code is that form._clean_fields() can return a different value from form[name].initial when they should be the same. This case is almost, but not quite, covered by ​test_datetime_clean_initial_callable_disabled() (the test can be adjusted to cover this case). As part of this ticket and in line with accessing data through the BoundField objects, I noticed that the code would also be simpler if the per-field logic of changed_data() were moved into a method of the BoundField class. It could be c

[W] `u04` django/forms/forms.py (line 145)
```
+     def _bound_items(self):

+         """Yield (name, bf) pairs, where bf is a BoundField object."""

+         for name in self.fields:

+             yield name, self[name]

+ 

```
`u05` django/forms/forms.py (line 146)
```
+         """Yield the form's fields as BoundField objects."""

```
>>> `u06` django/forms/forms.py (line 199)
```
-     def _field_data_value(self, field, html_name):

-         return self._widget_data_value(field.widget, html_name)

- 

```
`u07` django/forms/forms.py (line 208)
```
-         for name, field in self.fields.items():

+         for name, bf in self._bound_items():

+             field = bf.field

```
`u08` django/forms/forms.py (line 210)
```
-             bf = self[name]

```
[W] `u09` django/forms/forms.py (line 389)
```
-         for name, field in self.fields.items():

-             if field.disabled:

-                 value = self.get_initial_for_field(field, name)

-             else:

-                 value = self._field_data_value(field, self.add_prefix(name))

  ... (3 more lines)
```
`u10` django/forms/forms.py (line 396)
```
-                     initial = self.get_initial_for_field(field, name)

-                     value = field.clean(value, initial)

+                     value = field.clean(value, bf.initial)

```
`u11` django/forms/forms.py (line 438)
```
-         data = []

-         for name, field in self.fields.items():

-             data_value = self._field_data_value(field, self.add_prefix(name))

-             if not field.show_hidden_initial:

-                 # Use the BoundField's initial as this is the value passed to

  ... (17 more lines)
```
(other omitted units, not shown: u01 django/forms/boundfield.py; u02 django/forms/boundfield.py; u03 django/forms/boundfield.py)

## Item 145  (django__django-14007)

**Issue:** Database converters (from_db_value) not called for returning_fields on insert Description Making a subclass of BigAutoField, I've found that, unlike all other query pathways, on insert the returned integer is not passed through any database converters defined for the field - including the from_db_value hook. This means that a field which would normally use a wrapper class has instead a plain integer. Take this field: class MyAutoField(models.BigAutoField): def from_db_value(self, value, expression, connection): if value is None: return None return MyIntWrapper(value) def get_prep_value(self, value): if value is None: return None return int(value) And a model that uses it: class AutoModel(models.Model): id = MyAutoField(primary_key=True) Queried instances have the wrapper class for id: >>> am = AutoModel.objects.first() >>> am.id <MyIntWrapper: 1> But on creation, the returned integer is 

[W] `u01` django/db/models/base.py (line 874)
```
+                     if value is not None:

+                         converters = field.get_db_converters(connections[using])

+                         for converter in converters:

+                             value = converter(value, None, connections[using])

```
`u02` django/db/models/query.py (line 507)
```
+                             if result is not None:

+                                 converters = field.get_db_converters(connection)

+                                 for converter in converters:

+                                     result = converter(result, None, connection)

```
>>> `u03` django/db/models/query.py (line 520)
```
+                         if result is not None:

+                             converters = field.get_db_converters(connection)

+                             for converter in converters:

+                                 result = converter(result, None, connection)

```

## Item 146  (django__django-14404)

**Issue:** catch_all_view() does not support FORCE_SCRIPT_NAME. Description (last modified by SlavaSkvortsov) catch_all_view returns redirect to '%s/' % request.path_info (script name cut off there) instead of '%s/' % request.path (with the script name) Patch - ​https://github.com/django/django/pull/14404

>>> `u01` django/contrib/admin/sites.py (line 422)
```
-             path = '%s/' % request.path_info

```
`u02` django/contrib/admin/sites.py (line 424)
```
-                 match = resolve(path, urlconf)

+                 match = resolve('%s/' % request.path_info, urlconf)

```
[W] `u03` django/contrib/admin/sites.py (line 429)
```
-                     return HttpResponsePermanentRedirect(path)

+                     return HttpResponsePermanentRedirect('%s/' % request.path)

```

## Item 147  (sympy__sympy-13091)

**Issue:** Return NotImplemented, not False, upon rich comparison with unknown type Comparison methods should ideally return ``NotImplemented`` when unable to make sense of the arguments. This way, the comparison is delegated to the reflected method on the other object, which might support the comparison (see https://docs.python.org/3/reference/datamodel.html#object.__lt__, and your own article on the subject, https://github.com/sympy/sympy/blob/master/doc/src/python-comparisons.rst). The use case is if I implement some custom class, and want instances of it to be comparable with sympy objects. I go ```python class Foo(): def __eq__(self, other): if isinstance(other, sympy.Basic): # Or something else that makes sense return self._coefficient == other # Or something else that makes sense ... ``` Currently, this leads to an unsymmetric equivalence relation. For an instance ``f`` of ``Foo`` and a symp

[W] `u01` sympy/core/basic.py (line 315)
```
-                 return False    # sympy != other

+                 return NotImplemented    # sympy != other

```
[W] `u02` sympy/core/basic.py (line 331)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u07` sympy/core/numbers.py (line 699)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u08` sympy/core/numbers.py (line 707)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u09` sympy/core/numbers.py (line 715)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u10` sympy/core/numbers.py (line 722)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
[W] `u11` sympy/core/numbers.py (line 1260)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
[W] `u12` sympy/core/numbers.py (line 1278)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u13` sympy/core/numbers.py (line 1284)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u14` sympy/core/numbers.py (line 1298)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u15` sympy/core/numbers.py (line 1312)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u16` sympy/core/numbers.py (line 1326)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u17` sympy/core/numbers.py (line 1721)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
[W] `u18` sympy/core/numbers.py (line 1736)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u19` sympy/core/numbers.py (line 1742)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u20` sympy/core/numbers.py (line 1760)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u21` sympy/core/numbers.py (line 1778)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u22` sympy/core/numbers.py (line 1796)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
[W] `u23` sympy/core/numbers.py (line 2114)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u24` sympy/core/numbers.py (line 2120)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u25` sympy/core/numbers.py (line 2129)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u26` sympy/core/numbers.py (line 2138)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u27` sympy/core/numbers.py (line 2147)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u28` sympy/core/numbers.py (line 2833)
```
-         return other is S.Infinity

+         return (other is S.Infinity) if isinstance(other, Expr) else NotImplemented

```
`u29` sympy/core/numbers.py (line 2836)
```
-         return other is not S.Infinity

+         return (other is not S.Infinity) if isinstance(other, Expr) else NotImplemented

```
`u30` sympy/core/numbers.py (line 2842)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u31` sympy/core/numbers.py (line 2851)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u32` sympy/core/numbers.py (line 2865)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u33` sympy/core/numbers.py (line 2879)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u34` sympy/core/numbers.py (line 3054)
```
-         return other is S.NegativeInfinity

+         return (other is S.NegativeInfinity) if isinstance(other, Expr) else NotImplemented

```
`u35` sympy/core/numbers.py (line 3057)
```
-         return other is not S.NegativeInfinity

+         return (other is not S.NegativeInfinity) if isinstance(other, Expr) else NotImplemented

```
`u36` sympy/core/numbers.py (line 3063)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u37` sympy/core/numbers.py (line 3077)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u38` sympy/core/numbers.py (line 3086)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u39` sympy/core/numbers.py (line 3095)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
`u40` sympy/core/numbers.py (line 3220)
```
-         return other is S.NaN

+         return (other is S.NaN) if isinstance(other, Expr) else NotImplemented

```
>>> `u41` sympy/core/numbers.py (line 3223)
```
-         return other is not S.NaN

+         return (other is not S.NaN) if isinstance(other, Expr) else NotImplemented

```
`u42` sympy/core/numbers.py (line 3341)
```
-             return False    # sympy != other  -->  not ==

+             return NotImplemented    # sympy != other  -->  not ==

```
`u43` sympy/core/numbers.py (line 3350)
```
-         return not self.__eq__(other)

+         result = self.__eq__(other)

+         if result is NotImplemented:

+             return result

+         return not result

```
`u44` sympy/core/numbers.py (line 3356)
```
-             raise TypeError("Invalid comparison %s < %s" % (self, other))

+             return NotImplemented

```
`u45` sympy/core/numbers.py (line 3377)
```
-             raise TypeError("Invalid comparison %s <= %s" % (self, other))

+             return NotImplemented

```
`u46` sympy/core/numbers.py (line 3390)
```
-             raise TypeError("Invalid comparison %s > %s" % (self, other))

+             return NotImplemented

```
`u47` sympy/core/numbers.py (line 3401)
```
-             raise TypeError("Invalid comparison %s >= %s" % (self, other))

+             return NotImplemented

```
(other omitted units, not shown: u03 sympy/core/expr.py; u04 sympy/core/expr.py; u05 sympy/core/expr.py; u06 sympy/core/expr.py)

## Item 148  (sympy__sympy-14531)

**Issue:** StrPrinter setting are not respected by certain subexpressions For example, ``` >>> sstr(x + S(1)/2, sympy_integers=True) 'x + S(1)/2' >>> sstr(Eq(x, S(1)/2), sympy_integers=True) 'Eq(x, 1/2)' ``` The first output is correct, the second is not: the setting was ignored. Another example: ``` >>> sstr(Limit(x, x, S(1)/2), sympy_integers=True) 'Limit(x, x, 1/2)' ``` instead of the expected `Limit(x, x, S(1)/2)`. This also affects code generation: ``` >>> python(Eq(x, y)) 'e = Eq(x, y)' ``` instead of the expected `x = Symbol('x')\ny = Symbol('y')\ne = Eq(x, y)`. (Strangely, this behavior is asserted by a test.) A fix is forthcoming.

`u01` sympy/printing/str.py (line 88)
```
-         return '%s(%s)' % (expr.func, expr.arg)

+         return '%s(%s)' % (self._print(expr.func), self._print(expr.arg))

```
`u02` sympy/printing/str.py (line 143)
```
-         return '(%s, %s)' % (expr.expr, expr.cond)

+         return '(%s, %s)' % (self._print(expr.expr), self._print(expr.cond))

```
`u03` sympy/printing/str.py (line 206)
```
-             return "Lambda(%s, %s)" % (args.args[0], expr)

+             return "Lambda(%s, %s)" % (self._print(args.args[0]), self._print(expr))

```
>>> `u04` sympy/printing/str.py (line 209)
```
-             return "Lambda((%s), %s)" % (arg_string, expr)

+             return "Lambda((%s), %s)" % (arg_string, self._print(expr))

```
[W] `u05` sympy/printing/str.py (line 218)
```
-             return "Limit(%s, %s, %s)" % (e, z, z0)

+             return "Limit(%s, %s, %s)" % tuple(map(self._print, (e, z, z0)))

```
`u06` sympy/printing/str.py (line 220)
```
-             return "Limit(%s, %s, %s, dir='%s')" % (e, z, z0, dir)

+             return "Limit(%s, %s, %s, dir='%s')" % tuple(map(self._print,

+                                                             (e, z, z0, dir)))

```
`u07` sympy/printing/str.py (line 239)
```
-             + '[%s, %s]' % (expr.i, expr.j)

+             + '[%s, %s]' % (self._print(expr.i), self._print(expr.j))

```
`u08` sympy/printing/str.py (line 343)
```
-         return "Normal(%s, %s)" % (expr.mu, expr.sigma)

+         return "Normal(%s, %s)" % (self._print(expr.mu), self._print(expr.sigma))

```
`u09` sympy/printing/str.py (line 377)
```
-                     return 'Permutation(%s)' % str(expr.array_form)

-                 return 'Permutation([], size=%s)' % expr.size

-             trim = str(expr.array_form[:s[-1] + 1]) + ', size=%s' % expr.size

-             use = full = str(expr.array_form)

+                     return 'Permutation(%s)' % self._print(expr.array_form)

  ... (3 more lines)
```
`u10` sympy/printing/str.py (line 401)
```
-         p = ['    %s' % str(a) for a in expr.args]

+         p = ['    %s' % self._print(a) for a in expr.args]

```
`u11` sympy/printing/str.py (line 414)
```
-             (", ".join(map(self._print, ring.symbols)), ring.domain, ring.order)

+             (", ".join(map(self._print, ring.symbols)),

+             self._print(ring.domain), self._print(ring.order))

```
`u12` sympy/printing/str.py (line 418)
```
-             (", ".join(map(self._print, field.symbols)), field.domain, field.order)

+             (", ".join(map(self._print, field.symbols)),

+             self._print(field.domain), self._print(field.order))

```
[W] `u13` sympy/printing/str.py (line 632)
```
-             return '%s(%s, %s)' % (charmap[expr.rel_op], expr.lhs, expr.rhs)

+             return '%s(%s, %s)' % (charmap[expr.rel_op], self._print(expr.lhs),

+                                    self._print(expr.rhs))

```
`u14` sympy/printing/str.py (line 724)
```
-         return "Uniform(%s, %s)" % (expr.a, expr.b)

+         return "Uniform(%s, %s)" % (self._print(expr.a), self._print(expr.b))

```

## Item 149  (django__django-14376)

**Issue:** MySQL backend uses deprecated "db" and "passwd" kwargs. Description The "db" and "passwd" usage can be seen at ​https://github.com/django/django/blob/ca9872905559026af82000e46cde6f7dedc897b6/django/db/backends/mysql/base.py#L202-L205 in main. mysqlclient recently marked these two kwargs as deprecated (see ​https://github.com/PyMySQL/mysqlclient/commit/fa25358d0f171bd8a63729c5a8d76528f4ae74e9) in favor of "database" and "password" respectively. mysqlclient added support for "database" and "password" in 1.3.8 with ​https://github.com/PyMySQL/mysqlclient/commit/66029d64060fca03f3d0b22661b1b4cf9849ef03. Django 2.2, 3.1, and 3.2 all require a minimum version of mysqlclient newer than 1.3.8, so a fix for this could be backported to all currently supported versions of Django.

`u01` django/db/backends/mysql/base.py (line 202)
```
-             kwargs['db'] = settings_dict['NAME']

+             kwargs['database'] = settings_dict['NAME']

```
>>> `u02` django/db/backends/mysql/base.py (line 204)
```
-             kwargs['passwd'] = settings_dict['PASSWORD']

+             kwargs['password'] = settings_dict['PASSWORD']

```
[W] `u03` django/db/backends/mysql/client.py (line 10)
```
-         db = settings_dict['OPTIONS'].get('db', settings_dict['NAME'])

+         db = settings_dict["OPTIONS"].get("database", settings_dict["OPTIONS"].get("db", settings_dict["NAME"]))

```

## Item 150  (django__django-12039)

**Issue:** Use proper whitespace in CREATE INDEX statements Description (last modified by Hannes Ljungberg) Creating an index through: index = Index( fields=['-name’], name='idx' ) Will generate the valid but not so pretty CREATE INDEX statement: CREATE INDEX "idx" ON "schema_author" ("name"DESC) The following would be expected: CREATE INDEX "idx" ON "schema_author" ("name" DESC) This was partially fixed for indexes using opclasses in https://code.djangoproject.com/ticket/30903#ticket but it introduced a new quirk when opclasses is used without explicit ordering: index = Index( fields=['name’], name='idx' opclasses=['text_pattern_ops’] ) Will result in: CREATE INDEX "idx" ON "schema_author" (“name” text_pattern_ops ) Note the whitespace after text_pattern_ops. When used with a descending order it will look correct. Unfortunately in the fix in #30903 it was assumed that the col_suffixes passed to dj

[W] `u01` django/db/backends/ddl_references.py (line 85)
```
+             col = self.quote_name(column)

```
[W] `u02` django/db/backends/ddl_references.py (line 86)
```
-                 return self.quote_name(column) + self.col_suffixes[idx]

+                 suffix = self.col_suffixes[idx]

+                 if suffix:

+                     col = '{} {}'.format(col, suffix)

```
[W] `u03` django/db/backends/ddl_references.py (line 88)
```
-                 return self.quote_name(column)

+                 pass

+             return col

```
>>> `u04` django/db/backends/ddl_references.py (line 114)
```
-             col = '{} {}'.format(self.quote_name(column), self.opclasses[idx])

+             col = self.quote_name(column)

+             opclass = self.opclasses[idx]

+             if opclass:

+                 col = '{} {}'.format(col, opclass)

```
`u05` django/db/backends/ddl_references.py (line 116)
```
-                 col = '{} {}'.format(col, self.col_suffixes[idx])

+                 suffix = self.col_suffixes[idx]

+                 if suffix:

+                     col = '{} {}'.format(col, suffix)

```

## Item 151  (django__django-13344)

**Issue:** Coroutine passed to the first middleware's process_response() instead of HttpResponse. Description Like the title says, using ASGI (+ uvicorn in my case), the first middleware (according to the list in settings.py) receives a coroutine as its response parameter, while all other middlewares down the line receive a django.http.response.HttpResponse object. This seems to have caused an issue in the django-cors-headers package which is often placed first in order: ​https://github.com/adamchainz/django-cors-headers/issues/558 How to reproduce: Set up a django 3.1 project with an async server (uvicorn in my case) Create a dummy class-based middleware that prints the types of arguments it receives in its process_response method: class DummyMiddleware(MiddlewareMixin): def process_response(self, request, response): print(request.__class__, response.__class__) Set up the middleware as the first o

[W] `u02` django/middleware/cache.py (line 66)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
`u03` django/middleware/cache.py (line 72)
```
-         self.get_response = get_response

```
[W] `u04` django/middleware/cache.py (line 130)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
>>> `u05` django/middleware/cache.py (line 134)
```
-         self.get_response = get_response

```
[W] `u06` django/middleware/cache.py (line 175)
```
-         self._get_response_none_deprecation(get_response)

-         self.get_response = get_response

+         super().__init__(get_response)

```
`u07` django/middleware/cache.py (line 186)
```
+             self.key_prefix = key_prefix

```
`u08` django/middleware/cache.py (line 187)
```
-             key_prefix = settings.CACHE_MIDDLEWARE_KEY_PREFIX

-         self.key_prefix = key_prefix

- 

+             pass

```
`u09` django/middleware/cache.py (line 194)
```
+             self.cache_alias = cache_alias

+             self.cache = caches[self.cache_alias]

```
`u10` django/middleware/cache.py (line 195)
```
-             cache_alias = settings.CACHE_MIDDLEWARE_ALIAS

-         self.cache_alias = cache_alias

+             pass

```
`u11` django/middleware/cache.py (line 198)
```
-         if cache_timeout is None:

-             cache_timeout = settings.CACHE_MIDDLEWARE_SECONDS

-         self.cache_timeout = cache_timeout

+         if cache_timeout is not None:

+             self.cache_timeout = cache_timeout

```
`u12` django/middleware/cache.py (line 202)
```
-         self.cache = caches[self.cache_alias]

```
[W] `u13` django/middleware/security.py (line 11)
```
-         self._get_response_none_deprecation(get_response)

+         super().__init__(get_response)

```
(other omitted units, not shown: u01 django/contrib/sessions/middleware.py; u14 django/middleware/security.py)

## Item 152  (sympy__sympy-20801)

**Issue:** S(0.0) == S.false returns True This issue is related to those listed in #20033. As shown by @sayandip18, comparing `S.false` to `S(0.0)` returns 2 different results depending on the order in which they are compared: ```pycon >>> from sympy import * >>> S(0.0) == S.false True >>> S.false == S(0.0) False ``` Based on the results of comparison to `S(0)`: ```pycon >>> S(0) == S.false False >>> S.false == S(0) False ``` I assume we would want `S(0.0) == S.false` to return True as well?

>>> `u01` sympy/core/numbers.py (line 1384)
```
+         # Handle Python bool before sympification

+         if isinstance(other, bool):

+             other = int(other)

```
[W] `u02` sympy/core/numbers.py (line 1388)
```
-         if not self:

-             return not other

```
`u03` sympy/core/numbers.py (line 1392)
```
+         if not self:

+             return not other

```
`u04` sympy/core/numbers.py (line 1411)
```
- 

```
