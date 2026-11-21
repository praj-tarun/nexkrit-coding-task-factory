# Preferred default shipping methods

A storefront integrating Oscar needs to nominate preferred shipping methods for a basket estimate while still falling back safely when a preferred method is unavailable. Let callers supply an ordered preference list when requesting the default shipping method.

## Requirements
1. When preferences are supplied, return the available method matching the earliest preference in the list. A match is exact and case-sensitive against the method's `code`; do not trim or otherwise normalize either string.
2. If multiple available methods have the same matching code, return the first such method in the existing available-method order. Repeated preferences are allowed and have no additional effect.
3. If the preference list is empty, or none of its codes matches, return the first available method in the existing order. An omitted preference or `None` has the same effect.
4. Preferences must be a list or tuple of at most 5 strings, each containing 1 to 128 characters inclusive. Count Python string characters as-is, including whitespace; whitespace-only strings are valid but match only the identical code. Any other value, including an empty string element or a list with 6 entries, raises `ValueError` with the exact message `Invalid shipping method preferences.` Validate the entire list before looking up available methods, so this error wins even when no methods are available or an earlier preference would match.
5. Select from the methods returned for the basket and address, after existing shipping offers have been applied. Return the selected method itself, including any discount wrapper; a preference must not make an unavailable method available or change its charge.
6. Unchanged: if shipping is not required, the only candidate is the no-shipping-required method, regardless of other preferences.
7. Unchanged: when the available-method list is empty and preferences are valid, raise `django.core.exceptions.ImproperlyConfigured` with the existing message `You need to define some shipping methods`.
8. The preference argument is consumed by default-method selection and is not passed to the available-method lookup. Other existing keyword arguments continue to be forwarded unchanged.

## Interface
`oscar.apps.shipping.repository.Repository.get_default_shipping_method(basket, shipping_addr=None, preferred_method_codes=None, **kwargs)` returns a shipping method instance. `preferred_method_codes` is the ordered list or tuple of method-code strings, or `None`. The invalid-preferences exception text is `Invalid shipping method preferences.`; the existing empty-method exception text is `You need to define some shipping methods`.

## Out of scope
Do not add a customer-facing preference form, persist preferences, change the set or order of available methods, or change shipping prices, offer eligibility, models, or migrations.
