#!/usr/bin/env python3
"""The World in One Day -- Sunday 29 November 2026.

One deterministic image summing up 29 November 2026's world news:
43 dated stories, 10 regions, world map, UTC timeline, day in figures.

Self-contained: Python 3.13 standard library only. No network, no clock,
no randomness, no model calls. All news data is baked in below.
Own DejaVu Sans/Bold glyph atlases (baked offline into this file),
own PNG encoder (zlib + struct). One-sided claims are attributed to
their source in the headline ('X says ...', 'Report links ...',
'Officials say ...').

Writes entry.png (1024x1024, RGB) to $MAKEFUN_OUTPUT_DIR (default /output).
Two runs produce byte-identical output.
"""

import base64
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (250, 246, 234)
INK = (20, 20, 20)
RED = (179, 38, 30)
BLUE = (30, 64, 175)
SLATE = (47, 75, 124)
GREY = (110, 110, 105)
LIGHT_GREY = (210, 205, 190)
WHITE = (255, 255, 255)
GOLD = (212, 160, 23)
DARK_BLUE = (18, 38, 84)

# Glyph atlas (DejaVu Sans / Bold), baked offline - see /tmp/tweak-iter3/make_font.py.
# Coverage 0..15 per pixel, single row of 95 cells (printable ASCII 32..126),
# zlib+base64. Runtime: raw = zlib.decompress(base64.b64decode(data)).
# Faces: body (stories/captions/footer), head (headers), fig (big numbers),
# lead ("SPAIN VOTES"), mast (masthead title). fig/lead/mast only render
# the chars they ever print - the fit-check verifies every string printed
# with those faces uses only its charset.
ATLAS = {
    'body': {'size': 12, 'cw': 12, 'ch': 14,
        'adv': [4, 5, 6, 10, 8, 11, 9, 3, 5, 5, 6, 10, 4, 4, 4, 4, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 4, 4, 10, 10, 10, 6, 12, 8, 8, 8, 9, 8, 7, 9, 9, 4, 4, 8, 7, 10, 9, 9, 7, 9, 8, 8, 7, 9, 8, 12, 8, 7, 8, 5, 4, 5, 10, 6, 6, 7, 8, 7, 8, 7, 4, 8, 8, 3, 3, 7, 3, 12, 8, 7, 8, 8, 5, 6, 5, 8, 7, 10, 7, 7, 6, 8, 4, 8, 10],
        'data': 'eNrtW4mS2ygQFfeN/v9vt7maloQsO5NJdmuHqngwRtD08fpA2baf9tN+2k/7aT/tp/2RJtgPD/5mY3b2NVNio1+Z7l2LUlKhPCDaU9IHg5PJk0pj19FxKb9AqSGUBT8IZdLgotoHxwcJLniym1Fj3FqLK3GY1B+wpanBk+AV8meu+ZWmfNCU7QIVXyE5GkhTSJsNwfI+boxiOAfprH1O5rt2Yl2YI/Tsj/XPfSOv46ZxiY1+X6fyCvc1RlAeLsbZJN+21gXBcc22La8byrKErh+Cmbq5xDnM9BPW1mgOk52GqpgLhrJd64UstF/LyL8Q9Goh5sLjOp/2/zsNBM8v5g6maZ4xf5/9xB3lbGbSI9B0teKJFZMNVV1YNnKgUaJ8I1+0m2YnlZKKEP0Rq+WUr0nKZD50LI4dWNDSZTZARpodDUPn8XTwE3ME0K8I5uR++hCkzgr7Jn/dL3KvVFZTWXOMuYssj6NsEWhLftDmlLQex2OW2B/CqH1O5ptUKY3ld5U27I/1j30WAruOVypzZV3coa/iWF/q5Ma+blfbcnzwMHqpujYVzrqBOfUYpkrD1s/Wr9Tm+iE258sAa+Pwx/mJOW5vi+4Ktccrqs+OAopN0S2kYdd2kcW9AK29jjkvH9cxfN2nc5L4XnT4nvVtkMPWCG+4yuLXMUfEzbavPkbrWQ8fILgpn03fljADPp34gmmwzMRIfZKxnxyRkJZAyTw+7A5alYgCIuTyaBFzyAmDPbGCTbvoq/Iy9gZ0F1C8zDJHlcRlWKxIraouqOgswYQhj1QHCSZ05LvDkGRP44+Yw6Jfjfti8L5hjo+IOXV93oCvzB8MvYzHIy8J0pwxp/K2C6z0RQCAKTrFkmLjCQ8KRzE/dKL3pVsraxPls5Gx8FrLuJ6hZRZ6woIws6+MQMwRZoT0IlgiYJgznGgWCuM9msfRfrFMwa+YIJiCfVvwXvpiqhemEoLpA21j3zJ/cS6RtcTpcjr7+ocL7BdyComshsnXOUxCm6R6vTZkqk3PmOM4yVP21niVL+ZWIoCIWRzBjSHPbgtqipJMEgrmbL+KORPUqq6asMacqd3A68EgiFUQcxzKgu1Ux9CdFjxjvGNXZc/4gbpQd4zPBXjUemohJYpGxWynjCTGM85ARqFhZqggiNBdpGUWNtukmPQLDLnOf8IcMyOA4xww/CAb5ij4pWFOX9+7NZ1zvGMR3+Uj5lQQlhl9hTFOtZ9kDhi8ZkXdiB2qRzCH5RvMkTWxdy9twDsbh27k6NzQGQOh2VjJJRviyA0TxHI9Z8xpxt50DlCP66SbeAZ+N3GBOfVZ423hE13HwvqJXek87BsdurVCfme63eM0wiKvjp9Vsr49IWPZDv7x4hI1Kmud052lDCGQE/8ezDlJQ7KEvg8l7GLkEP5UGNSxRNLXIk2Sy6D0nFt9hDkiHklWcYk5dg7vu5n5O2KOAx3resv3BLKTU3VHl6d9d6jy4Hb7opR42ocALo0cx4ba+uPcpNhhTcydEgQGzgFgAyEcnPgwqggY32epfJFic9hlzm7n/E5anQ8oxnDO/oA5e7iJf6zhaeuYA8DVGN3paYgSrVTZbNfxkluhoieS86wxR6cpPfgLGa3r+u1naKN2gu4KcZtgDjx4E+d86M7KmTppbObloCcc40hWCLDu4lurH0Tbh/ERvN5jjgtsNa4LH9seZJ1Kw/DYhE5K25anR5fxJrcimFPOMtIQtrMSZoqqNBC2ognDs3wKg5N0ZmrN0ZBJJqFqGfKCDzzfZAoySx1bTMZsymH6UR4hWoiy0CzAJL1+mRdbv6whhxZGxTO0WKvX2aM5Yo5eYo5JNJTttsxg0NBqX4sYQF5m5ggYGFSbYnzIV+eYQnits2F/kXzBAo1MFIzwm7b1RIFXExlmUqSomoDlAnPMCwyp811oJaO34hysvJzniAQ61DFni7phjjxgSwpD6PKEOX7EIRtTLtvXmMOyYENXgNwMKt10h+es1pEr9inmHHT+Q8zR4F9GTFbznXYgmQjQxSk+iMCmsyeaT+fUdYx7wJzo7+KfGnuUOjdZp0pzmBKh87IvOlCv+QPmlOd0QLkb42XfTe/IURixbkLOrJAmlPQJc2Qe8ZvzNoD5XEILtjYXFmIOEDuqcW816ydbEJBhSV+PDbliYq8xx91eRC3inFvMiYSfRd+WuZU+VLKHjDToScoEN7qMWNG1iTSz+lPkgpjGBHPu4e7vnTjHmwvmlDgyVegldZtR3+AnrGAET65Y0een9zFHCQSd05wI/m9gjsyNEbz5/R5r0X1P495RuH2NOSA6ZDPfVSj057YcqeGQSDRN3aD84emXMadWotIHmJNIUYNgTp3/EebYxG8xR38ZczamPeL2AXP4nA9RDYrSuiC07fbusp8MYvg4o4InteKjIc/aMm/mc7WXu+trMIvQV2WAOdNNtzKyDC3+lPsVOQ63wl4/Ys7dBZbga7UqlZNZGZqIcIKcUSPmoCUlLttGVXaobqBxzrTyeq4Z/8yki9J5ovm5nkMO03OrWG2awF0R6SiEtFqpwHHmX2NIm/8J5mwIOqfxUgwfmLOFGOf6rcxz3ZeMdzaykTudcaPKZNR1wSWiGFPJTHytrZRa0ayXkWfdtsQc6pA+xJyCFVh7eie3IuNUtUu8xvInmCMUfn0Dc97LrY43RsgJWusoc0YOuCWTJyNKmLn3y0Ie8Wg+xKVd39Zzwq/Xc7zcMqpDSmjOpYDMkio7ljpb8vmCWobGBZk/Yo67URNy5XA4lswO62k6pNR5wXbIgsLIp5wNBIKGZy3jo55T7nmxFkdBxqVZlzDWphWdV5oX91ZqdWvVa8hKlOC3AWb39pCzxDwKSRA62R5/1/F+s14yvWF71PbrfJ/FB5hTgpi5pjnMQcwRPf3lMeJFOF3nMt4CHZHJvTnFjfIDCm9Ls/TtiuXrkqXycgqGlWN8Vu+xhJD2ijn07vszzIEcxEaMc96pIZdxc3WnNQf/CHM2BJ03MOe9GvJcRwVrMc6xeeKAJfM3s09LLaFNK1wW/nNcS+7jlCZP1ftSDfk2zhGMzfe+/DyNqLdtzZxEeQeMX+7jGUm31H0tBEOFKB/jnHjYZN5X1iBm3ARK0hcaX6Pb5nVfJZkEiOQ+lGwG8IHjMF+uYpv46euNZP12V84MH9enXQhikt+IkIPlEiNUQWL7Y9gq8cXBOt6lR+fQC6A6zue+yLc2v4bHtS8EFgQ1X+2rzKh3HfbVZhYU6BOMCoboTqWFlX3bIL/cNnMSQh4xh1wwfFrPARXA8P9wB326K+dEIRRb8IELNuKAMs4XvDreic8jnu/Ty7PlN7oOvSs/3OmTe3y6jiSvbYKA+bY6C5PsoJ9NRytZOGdWkPnprtzcYM5XXvyljuSzt+KI3wlvvI/k3oiBt39Zc195uL0T6P7wK/i/493GG2boP87//ZDTS3If5/+KPigl7QN/1e/i//mtO2u/71zy9v0mhbViijk65p//WfLvbOT/Pvyx5uX/l9/tlvQbNxAuuAf3+lzoeFeQp3KF/j7IZ+HeM/Lle8hrvf4HxC1isw=='},
    'head': {'size': 16, 'cw': 18, 'ch': 19,
        'adv': [6, 7, 8, 13, 11, 16, 14, 5, 7, 7, 8, 13, 6, 7, 6, 6, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 6, 6, 13, 13, 13, 9, 16, 12, 12, 12, 13, 11, 11, 13, 13, 6, 6, 12, 10, 16, 13, 14, 12, 14, 12, 12, 11, 13, 12, 18, 12, 12, 12, 7, 6, 7, 13, 8, 8, 11, 11, 9, 11, 11, 7, 11, 11, 5, 5, 11, 5, 17, 11, 11, 11, 11, 8, 10, 8, 11, 10, 15, 10, 10, 9, 11, 6, 11, 13],
        'data': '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'},
    'fig': {'size': 22, 'cw': 24, 'ch': 25,
        'adv': [8, 10, 11, 18, 15, 22, 19, 7, 10, 10, 12, 18, 8, 9, 8, 8, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 9, 9, 18, 18, 18, 13, 22, 17, 17, 16, 18, 15, 15, 18, 18, 8, 8, 17, 14, 22, 18, 19, 16, 19, 17, 16, 15, 18, 17, 24, 17, 16, 16, 10, 8, 10, 18, 11, 11, 15, 16, 13, 16, 15, 10, 16, 16, 8, 8, 15, 8, 23, 16, 15, 16, 16, 11, 13, 11, 16, 14, 20, 14, 14, 13, 16, 8, 16, 18],
        'data': 'eNrtneuSoyAQRgVBGxB4/7ddQTTKJTVu7WSjfudPqhgGDYl40jTYdQAAAAAAAAAAAAAAAAAAAAA8BSY4OgEAAK4+lAvRoxsAKOk9oRPaQ8eojaZy8OByJCKWF4u5utFjXp9JCuUkaocY5oayj0DSiixOaJhbUscjCHoh8pZC9aE8UZrPpywGAFwV7r3X6AYA4DmnkM5HVKYmqTiLhPWpuKhv1/KpNAsR/3As077RUDeuf9g3RP7F4cPkUyp1R19iuloMAIDnAHC3GzkZbzXJK/yyp3o85BcRDd9YxSL3HN+ov3mON/khmD3jOcqf8pzpVX44VbMVC1wCAMBzALjvhbHdCO33nyzzfvzwIYODDF0fXvqj51hta54zzcLYT7mHdHrs53JTlL/MpfCcqTZvJcMnNR+CS7NvZ523cpm4BO9yYvmUKWtm4ktruAgAgOcAcFvCDdB6a+E5VWQaN2Q+fnC29F3mOVxuw00tUMIqISAxt2xrnqMa3uXaWeMh+jTlBeG8hywwpNP5hVfMXAFwJ88Ryujh0f3A4g9EqY3qQ4alMSmRcinvH98/TyP83h9Cfg4TF8jR+bzn6BjOWQTF1Ryx4Rz2jecc4znMeceqnqO56Fnl81Idb62pMLm28DRRFjxnzM4vnDr5hk8BAC7pOUa1EgGfdV9L/SCXnEnLNw+kev4AuC/h935/mTzkz3vOtPqKqzhN23NYbX6qW+atqBAa2dlmfo452lJIQo7RH6dY/eq2ZTskQta0ZdmpB1dSeQAIAHBpz1l58vzVLk/S2V137PsHEZ1nfR+suspP+s97jlvzcooEnbeeoyphkiURymZvQMaK9k0e8pA33F64pSpXL6UVYIYX+pPeFhJ0ALiR5xjOwjy7f/BGOtFzJrksltViXBMgY//YQRgEdJ7FmoZsvtxuyQTm72h8/VhI9uA54qeeQzUNWXraHXfcYS7GWWqeYxRpl+fzqKUN5crA0HIRu+ywLHmO0zzTqxDAnTw8B4B7eQ5LQ9CDdwvp08BJaXxbh2qe/K+ahwBufGGYN/GBL0L7PR/bv3nzHHcinqOrvanM5Ip5Yb3YU+k5Iv4/t9lwpdJ1KmrXaW1sC+doohcd05d3gSF4DgD38Zw4Dy2eHbDoUz+MaUjUafje+sfBc572lRhNZd+Vb+M/xXP+Ij+HxZho/QxjHHWfKDy/oXU5OFHFmcZsuFp/n8TzyUM3rgznrOusRDFfP7oYGUL8FoBbeY5Zb/QP95z9+ou95xh4zlO/FCrcgL//srjCeqsYglHv2qOD5+yoLNAasuFKrr9HbOk5Y+XAam22cv5h1Zb0n9+SCADwe56DeM7iObrhORqe8zjY8qWgcEP8/nU3Fc+hk9Gdk/Wb++e0PCcuYhzr/dwtC79/4jmcv7xIH3sgXp8176psW7hlJrfmo6dPTgICAH7dc5CfA88BR4QlwWbPCRv+fv86xIrnmJM36rP1W/sh90QUIzdE+wxuHjQnbWTcH/RqmI/K484N+3mr3TbGh3kr6ZVgHVd5/XjBKsYqC7qqKhZiPLbvuC4Sg0beMTFh+xwAbuY5Ztno/OnrreA5YPOcXTjh+y+L/+A5redbDbsF3o3+3PsP1avvbaqQlurzsPj2oNB8W+Sp9hEy15gWm66Rfg4AOOk52D8HngOO18W23Mpe4HmOFc+Zytzbf+o5zeeV/63naPYTzxHN+n3a9sr2pZBVJuTX6t4NXc1zNDQHgDt5DvZDhueAwh3EoLwZrhHjLJ5Xzs7m0Q5EdG4AYKM2mvL+6WnjMG/1Kj78CxOjMsaose5Y41w9O6okbYyu1ZdzS6p4KJXMjrirPjekhuxN82FuRVOPCwCA+4zm8flNeL4VSw9A7tOoKNOwv5aHERfrLx4nv5fNWBN4bAEAAAAAbuo5hOVCAAAAAHgHN5cNcg4k8fkBAAAAAAAAAADgm/gD2wZpdQ=='},
    'lead': {'size': 34, 'cw': 38, 'ch': 40,
        'adv': [12, 16, 18, 28, 24, 34, 30, 10, 16, 16, 18, 28, 13, 14, 13, 12, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 14, 14, 28, 28, 28, 20, 34, 26, 26, 25, 28, 23, 23, 28, 28, 13, 13, 26, 22, 34, 28, 29, 25, 29, 26, 24, 23, 28, 26, 38, 26, 25, 25, 16, 12, 16, 28, 17, 17, 23, 24, 20, 24, 23, 15, 24, 24, 12, 12, 23, 12, 35, 24, 23, 24, 24, 17, 20, 16, 24, 22, 31, 22, 22, 20, 24, 12, 24, 28],
        'data': 'eNrt3dt2mzoUBdBwB4Px//9t03Axxthuz7GIQud8atIEK4LBYCFp6+MDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP4dSV5WVVXmSVStyorPRlVFnjpBAADwbufLII2uRbMypnbVP/s8z81vv74stn60bOeub4tXZ6jvmnyXsFr3189s6/vLtbts+k8fdvr61W75rWr4ZDcMAACOKZueoONJPJJhwF7tk1fJML/t/y57fYbO4bNh1r+6Jt6ZDPP7tyXD4Rt3DAAAjqmZn+4lw38hGc7Z5lEyrO6yVfH6DAU/RWl/2TMZjn9htUimw9EydwwAAI7p+sSdx9IkyTBor6ZPk2G5Ea6K18kw9NXTXvZNhvX6bUkd2esTAAB4q+L6CH2KK8Oc21keU7t+fDI8PUuG2by+MPlIijFs9enmsdr60xTZuqCNT8fxziz5/HdetVvJsBmvlvO4FHH0vz4wW/3JlTsGAADHdFqUEomlEGWsCewgyXCMO9vJsLtddNpsvzRY9sS0ADDoPMty1fVJ+fhtQfOWpLpaVpjHVqYJAADeKRkyYRPTpE3JMHAybB8nw3z5E4ukmD7piXKHKb/1X8xYfU8yLG9LkTarfgEAgEMZyo00eVTPvZJh2GQ4JKzNZNisx//GqFg96Yn0En6iZf0XH/GeZJjcLp/sH+/xAQAAP183Pv72Mc2VkwzDtb6ZU9NmMjzfpap+K2fd9ESyw64nY8HU+k+u0Pckw3Ge9TiPtohrvjUAALxXNhVcbGKqr7Gob/IllpGaIyTD7Dzlwa1kuBHyTlsbvN/0RL7DbNL8usd9lSe7JMObMHiymSEAAEdWT0/4eUw1+dd7Ipjl+sZkWE6xaSsZZvchb7hELsnDnki6PbatuLkmujIJnwzH0dJykZhzdwwAAI6pn1eVnSN69JUMAybDYQJxsZ0M8/v9C8utEjTDsU75p2o8W4HfKuS3l0Rfhk+Gi6Izpc0MAQA4ssVIYR3RdDnJMGQyLMZz/nfJMHt6hnYobJv3t59XBU+G2XW0tP3RZx4AAF44XR94s4hKbEiGIZPhMGhY/mkyrB6PGS6dgrc/qW+zYRY6GY7lmaq5+qrNDAEAOKZk+Yh9jqcs/2Ku4pcskv46SDLMh3cAT9YZLsfjnqwzXNinU7KqvabDJngyrKYDVe86IgAAxGjczHuIX6d4hufsWhE0GQ6jhdWT2qTL0NU+rk06F4SpdxxNy14ubHxbMpzfnJx3mS8LAADfpLtfLRbFjDnJMGwy/BoZ7LutQeJuHbqSfuuNwWJUN0t3n4E8vMS4BE+G0/LCbGvYFAAAjiLdCIZRbGkoGYZNhlO02kiG9Xp7hnKzvsz39kS2VzIctjQ81zutpAQAgG9RbyXDGBZTSYaBk2H6MBmO/3OexsfGIcN1ZaLdeyIr7pJhHz4Zfixr3tjMEACAgzpvJcNLFkvDJMNgyXAMT1slh8bhxHaIgmm3XWBm954oLucqvW1ju0MybBY7KLphAABwTOMOBXMF0LyLZUvDu8gaybYVx0mGaf8oGY6DhJe+LvKi6VdDiN+YDH+HvabM82KqQFPtkAyzvauvAgDA7pp16CpjGRuRDEMnw+tM4rttStY7yv++JNJv74nivlHJDslwcSlm7hgAABzSODi0KC2SXCLZ0lAyDJ4Mp6HBjbN9Fw3P2ff3xH0yzD/2SIZVTOtvAQAggPK+FH8bSQ1GyTB4Mpwjz8Z7gOR00/lNEkFPZKsdVs5P6sG8MxnOtXpsZggAwEHV7W83D/fF17e+P4ad2pVIwtjQrp+aEYbWTxNDk7FrNxNWWk9BrKvSSHoiLZupUX1bPttbsPpq3JvWyzZjP9nMEAAA+AelWZ6lETYqwlYBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIfzC1Vpno8='},
    'mast': {'size': 42, 'cw': 46, 'ch': 49,
        'adv': [15, 19, 22, 35, 29, 42, 37, 13, 19, 19, 22, 35, 16, 17, 16, 15, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 17, 17, 35, 35, 35, 24, 42, 33, 32, 31, 35, 29, 29, 34, 35, 16, 16, 33, 27, 42, 35, 36, 31, 36, 32, 30, 29, 34, 33, 46, 32, 30, 30, 19, 15, 19, 35, 21, 21, 28, 30, 25, 30, 28, 18, 30, 30, 14, 14, 28, 14, 44, 30, 29, 30, 30, 21, 25, 20, 30, 27, 39, 27, 27, 24, 30, 15, 30, 35],
        'data': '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'},
}


def _load_face(f):
    """Decode one atlas face: (cell_w, cell_h, raw_bytes, advances)."""
    return (f['cw'], f['ch'],
            zlib.decompress(base64.b64decode(f['data'])), f['adv'])


FACE = {name: _load_face(f) for name, f in ATLAS.items()}

# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        row = bytes(bg) * w
        self.buf = bytearray(row * h)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        if w <= 0 or h <= 0:
            return
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def blend(self, x, y, c, v):
        """Blend one pixel: v = glyph coverage 0..15 (15 = fully opaque)."""
        if v == 0 or not (0 <= x < self.w and 0 <= y < self.h):
            return
        i = (y * self.w + x) * 3
        if v >= 15:
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]
        else:
            w = 15 - v
            self.buf[i] = (c[0] * v + self.buf[i] * w) // 15
            self.buf[i + 1] = (c[1] * v + self.buf[i + 1] * w) // 15
            self.buf[i + 2] = (c[2] * v + self.buf[i + 2] * w) // 15

    def text(self, x, y, s, face, c, bold=False, bold2=False):
        """Draw string s at (x, y) with atlas face; y = top of glyph cell.
        Glyph cells of one face tile without overlap (pitch == cell height),
        so text rows can never overlap. Returns end x.
        bold=True draws each glyph twice, 1px apart (synthetic bold):
        same advance, so layout never shifts; strokes get ~1px thicker,
        which survives the ~300px downscale better.
        bold2=True draws each glyph three times, 0/1/2px apart: strokes
        get ~2px thicker, for the dense story list only (advance still
        unchanged, layout never shifts). Narrow glyphs (i/l, advance 3)
        were checked on the full-res crop: no glyph collisions."""
        cw, chh, raw, advs = FACE[face]
        stride = 95 * cw
        cx = x
        for ch in s:
            o = ord(ch) - 32
            if o < 0 or o >= 95:
                o = 0
            a = advs[o]
            cell = o * cw
            for dx in ((0, 1, 2) if bold2 else (0, 1) if bold else (0,)):
                for yy in range(chh):
                    rbase = yy * stride + cell
                    for xx in range(a):
                        v = raw[rbase + xx]
                        if v:
                            self.blend(cx + xx + dx, y + yy, c, v)
            cx += a
        return cx

    def text_w(self, s, face):
        advs = FACE[face][3]
        return sum(advs[ord(ch) - 32] if 32 <= ord(ch) < 127 else advs[0]
                   for ch in s)

    def text_center(self, cx, y, s, face, c):
        self.text(cx - self.text_w(s, face) // 2, y, s, face, c)


# ---------------------------------------------------------------- PNG writer


def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    # zlib level 6 (tweak iter-2): ~2.4x faster than level 9, decoded
    # pixels byte-identical, output still deterministic.
    idat = zlib.compress(bytes(raw), 6)
    png = (b'\x89PNG\r\n\x1a\n'
           + _chunk(b'IHDR', ihdr)
           + _chunk(b'IDAT', idat)
           + _chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- data
# World map: dot-matrix land mask. Grid 96 cols x 48 rows covering
# longitude -180..180 and latitude 75N..55S. Each entry: (row, [(c0, c1), ...])
# inclusive column ranges. Stylised, hand-drawn from a world outline.

LAND = [
    (0, [(6, 10), (16, 28), (33, 36), (47, 50), (52, 88)]),
    (1, [(5, 11), (15, 29), (33, 37), (46, 50), (51, 90)]),
    (2, [(4, 12), (14, 30), (33, 37), (46, 51), (51, 91)]),
    (3, [(4, 12), (13, 30), (33, 37), (46, 51), (52, 91)]),
    (4, [(3, 12), (13, 30), (41, 42), (46, 52), (53, 92)]),
    (5, [(3, 12), (13, 30), (41, 42), (46, 54), (55, 92)]),
    (6, [(4, 11), (12, 31), (42, 43), (45, 46), (48, 51), (53, 92)]),
    (7, [(4, 9), (12, 32), (34, 35), (42, 44), (45, 46), (48, 51), (52, 92)]),
    (8, [(6, 10), (11, 32), (42, 44), (45, 56), (57, 92)]),
    (9, [(9, 32), (42, 44), (45, 56), (57, 92)]),
    (10, [(9, 31), (42, 44), (44, 57), (58, 90)]),
    (11, [(9, 30), (43, 52), (55, 62), (63, 78), (79, 88)]),
    (12, [(8, 29), (44, 52), (53, 58), (60, 76), (78, 88), (89, 90)]),
    (13, [(8, 28), (44, 52), (53, 57), (60, 75), (76, 88), (89, 90)]),
    (14, [(9, 28), (44, 50), (51, 58), (60, 68), (72, 86), (88, 89)]),
    (15, [(10, 28), (44, 50), (51, 58), (62, 68), (72, 86), (88, 89)]),
    (16, [(9, 27), (45, 49), (52, 58), (61, 67), (72, 84)]),
    (17, [(6, 14), (26, 28), (42, 52), (53, 58), (61, 67), (72, 80), (84, 84)]),
    (18, [(7, 15), (24, 27), (40, 53), (54, 59), (61, 66), (72, 80), (82, 83)]),
    (19, [(8, 15), (24, 26), (40, 54), (55, 59), (62, 66), (72, 80)]),
    (20, [(9, 16), (38, 44), (46, 54), (55, 59), (62, 65), (72, 79), (82, 83)]),
    (21, [(10, 16), (38, 44), (46, 54), (63, 65), (72, 79), (82, 84)]),
    (22, [(11, 16), (38, 42), (45, 53), (64, 64), (73, 78)]),
    (23, [(12, 15), (38, 42), (45, 53), (73, 78)]),
    (24, [(12, 15), (39, 41), (45, 52), (74, 77)]),
    (25, [(12, 17), (39, 41), (46, 52), (74, 77), (78, 84)]),
    (26, [(13, 18), (40, 41), (46, 52), (76, 85)]),
    (27, [(14, 20), (21, 30), (44, 52), (76, 85), (87, 90)]),
    (28, [(14, 21), (22, 30), (44, 52), (77, 86), (88, 91)]),
    (29, [(15, 21), (22, 30), (44, 51), (77, 86), (88, 91)]),
    (30, [(15, 22), (23, 29), (44, 50), (78, 84)]),
    (31, [(16, 23), (24, 29), (44, 50), (78, 84)]),
    (32, [(16, 24), (25, 28), (44, 49), (82, 92)]),
    (33, [(17, 25), (26, 28), (44, 49), (52, 53), (82, 92)]),
    (34, [(17, 26), (26, 28), (44, 48), (52, 53), (82, 92)]),
    (35, [(18, 26), (27, 28), (44, 48), (52, 52), (82, 92)]),
    (36, [(18, 26), (27, 27), (45, 48), (83, 91)]),
    (37, [(19, 26), (45, 47), (83, 91)]),
    (38, [(19, 25), (45, 47), (84, 90)]),
    (39, [(20, 25), (45, 46), (84, 90)]),
    (40, [(20, 24), (45, 46), (85, 89)]),
    (41, [(21, 24), (85, 89), (92, 93)]),
    (42, [(21, 23), (92, 93)]),
    (43, [(22, 23), (92, 92)]),
    (44, [(22, 23)]),
    (45, [(22, 22)]),
    (46, [(22, 22)]),
    (47, []),
]

# Region pins on the map: (number, lat, lon). Numbers match story groups.
PINS = [
    (1, 40.4, -3.7),    # Europe - Madrid
    (2, 31.5, 34.5),    # Israel & Gaza
    (3, 24.7, 46.7),    # Gulf & Yemen - Riyadh
    (4, 50.4, 30.5),    # Ukraine & Russia - Kyiv
    (5, 25.0, 121.6),   # East & SE Asia - Taipei
    (6, 34.5, 69.2),    # South & Central Asia - Kabul
    (7, 0.3, 32.6),     # Africa - Kampala
    (8, 38.9, -77.0),   # North America - Washington
    (9, -12.0, -77.0),  # South America - Lima
]

# Stories: (region_no, region_name, headline, source)
# Every headline is written to fit one line; one-sided claims are
# attributed inside the headline ("X says ..."). No winner of the
# Spanish election is claimed: polls were still open at image time.
STORIES = [
    (1, "EUROPE", "Spain snap vote; exit polls put PP ahead, Vox kingmaker", "Reuters"),
    (1, "EUROPE", "Data shows France in recession as deficit battle goes on", "Wires"),
    (1, "EUROPE", "UK says cyberattack hit benefits; DWP systems offline", "BBC"),
    (1, "EUROPE", "Kate Middleton recalls cancer therapy in BBC film", "BBC"),
    (1, "EUROPE", "Meloni confronts Zelenskyy over Benghazi incident", "Wires"),
    (2, "ISRAEL & GAZA", "Netanyahu offers Eisenkot first turn as PM in coalition bid", "FT"),
    (2, "ISRAEL & GAZA", "Israeli strike kills two MSF workers in Gaza; Israel says Hamas", "MSF"),
    (2, "ISRAEL & GAZA", "Eight European states urge PA elections in early 2027", "Al Jazeera"),
    (3, "GULF & YEMEN", "Pakistan sends troops to Saudi Arabia as Houthi attacks go on", "Military"),
    (3, "GULF & YEMEN", "Iran says two tankers hit mines in Hormuz amid US blockade", "IRGC Navy"),
    (3, "GULF & YEMEN", "Saudi coalition says it stopped five Houthi missiles", "Coalition"),
    (3, "GULF & YEMEN", "Coalition says it hit assets backing Houthi assaults", "Coalition"),
    (4, "UKRAINE & RUSSIA", "Russia says it shot down 1,246 Ukrainian drones overnight", "Russia"),
    (4, "UKRAINE & RUSSIA", "Zelenskyy warns of imminent major Russian attack on grid", "AP"),
    (4, "UKRAINE & RUSSIA", "Ukraine says it hit three Russian oil sites; 40 in 50 days", "NYT"),
    (4, "UKRAINE & RUSSIA", "Ukraine says Russian strike on Nizhyn kills seven", "Wires"),
    (4, "UKRAINE & RUSSIA", "Ukraine says Russian strike on Zaporizhzhia kills one, injures two", "Wires"),
    (4, "UKRAINE & RUSSIA", "Saab signs $492m deal for radar systems for Ukraine", "Saab"),
    (4, "UKRAINE & RUSSIA", "Russia-linked subversion in Europe up 16%, report says", "Report"),
    (5, "EAST & SOUTHEAST ASIA", "Taiwan vote: governing party gains, KMT holds Taipei", "Al Jazeera"),
    (5, "EAST & SOUTHEAST ASIA", "China to trade solar and wind power in real time, cut coal", "FT"),
    (5, "EAST & SOUTHEAST ASIA", "Data shows China profit growth fastest in five months", "Wires"),
    (5, "EAST & SOUTHEAST ASIA", "North Koreans say jailed and beaten for being Christian", "Wires"),
    (5, "EAST & SOUTHEAST ASIA", "Report links Alice Huang to Nvidia smuggling ring in Shanghai", "Wires"),
    (5, "EAST & SOUTHEAST ASIA", "Dissent groups say airstrikes kill 60+, 30 at a wedding", "Dissent groups"),
    (6, "SOUTH & CENTRAL ASIA", "Officials say blast at Kunar school kills 10, wounds 100", "Officials"),
    (6, "SOUTH & CENTRAL ASIA", "Reports say Hasina hometown burns; one killed", "Wires"),
    (6, "SOUTH & CENTRAL ASIA", "Delhi swelters through summer nights", "Wires"),
    (7, "AFRICA", "Uganda begins Africa's first mRNA Ebola vaccine trial", "One Turn"),
    (7, "AFRICA", "Kenya cult leader guilty of manslaughter of 100+ followers", "Wires"),
    (7, "AFRICA", "Algeria local elections: voting ends, count begins", "Wires"),
    (7, "AFRICA", "Minister says Nigeria eyes $8tn halal market, deeper Turkiye ties", "Minister"),
    (8, "NORTH AMERICA", "US opens cartel tip hotline, angering Mexico", "CBS/AFP"),
    (8, "NORTH AMERICA", "US repelled drone incursion at RAF Lakenheath; officials suspect Iran", "FT"),
    (8, "NORTH AMERICA", "Macy's 100th Thanksgiving parade held after weather delay", "Wires"),
    (8, "NORTH AMERICA", "Protesters march in San Juan as living standards fall", "Wires"),
    (9, "SOUTH AMERICA", "El Nino floods hit Peru and Ecuador, forcing rescues", "Wires"),
    (9, "SOUTH AMERICA", "Argentina picks Israeli Atmos howitzers for artillery", "Wires"),
    (10, "TECH & WORLD", "OpenAI countersues Apple over vendor pressure claims", "TechCrunch"),
    (10, "TECH & WORLD", "SpaceX allocates $44bn for Nvidia chips for cloud push", "Wires"),
    (10, "TECH & WORLD", "Beach Boys frontman Mike Love dies at 85", "Wires"),
    (10, "TECH & WORLD", "Duterte ICC trial begins at The Hague", "Wires"),
    (10, "TECH & WORLD", "Jordan says terror attack at church kills 10", "Wires"),
]

# Day in figures: (big number, caption line 1, caption line 2)
FIGURES = [
    ("38.7m", "voters in Spain's", "snap election"),
    ("1,246", "drones Russia says", "it shot down"),
    ("60+", "killed in Myanmar", "airstrikes"),
    ("10", "students killed in", "Kunar school blast"),
    ("$492m", "Saab radar deal", "for Ukraine"),
    ("$44bn", "SpaceX spend on", "Nvidia chips"),
]

# Timeline: (time label, event line 1, event line 2)
TIMELINE = [
    ("00:00 UTC", "The day begins", "around the world"),
    ("MORNING", "Taiwan results in;", "Algeria polls close"),
    ("19:00 GMT", "Spain polls close;", "exit polls out"),
    ("NIGHT", "First Spain results", "expected"),
]

SOURCES_LINE = ("Reuters, AP, BBC, Al Jazeera, FT, El Pais, TechCrunch, "
                "CBS/AFP, NYT, MSF, One Turn")
SOURCES_LINE2 = "and wires - 29 Nov 2026"

# ---------------------------------------------------------------- layout

MAP_X, MAP_Y, MAP_W, MAP_H = 16, 243, 620, 174


def draw_masthead(c):
    c.text_center(512, 9, "THE WORLD IN ONE DAY", 'mast', INK)
    c.text_center(512, 62,
                  "SUNDAY 29 NOVEMBER 2026 - 43 STORIES - 10 REGIONS - ALL TIMES UTC",
                  'head', INK)
    c.hline(16, 86, 992, RED, 3)


def draw_lead(c):
    c.text(16, 92, "LEAD STORY", 'head', RED)
    c.text(16, 112, "SPAIN VOTES", 'lead', INK)
    c.text(16, 156, "Snap election: 38.7m vote for 350 seats;", 'body', INK)
    c.text(16, 171, "PP leads, Vox may be kingmaker - no winner yet.", 'body', INK)
    c.text(16, 186, "Polls close 19:00 GMT; first results an hour later.", 'body', INK)
    # Spanish flag on a pole, ballot box with a ballot, seat counts.
    # (Drawn high so the source line below clears the ballot box.)
    c.vline(700, 112, 54, INK, 3)
    c.rect(703, 112, 60, 8, RED)
    c.rect(703, 120, 60, 8, GOLD)
    c.rect(703, 128, 60, 8, RED)
    c.rect(732, 138, 26, 26, WHITE)
    c.frame(732, 138, 26, 26, INK, 1)
    c.line(736, 154, 742, 160, BLUE)
    c.line(737, 154, 743, 160, BLUE)
    c.line(742, 160, 754, 144, BLUE)
    c.line(743, 160, 755, 144, BLUE)
    c.rect(700, 162, 90, 34, WHITE)
    c.frame(700, 162, 90, 34, INK, 2)
    c.rect(725, 160, 40, 5, INK)
    c.text(810, 136, "350 SEATS", 'head', INK)
    c.text(810, 156, "176 TO WIN", 'head', RED)
    c.text(680, 201, "Sources: Reuters, El Pais, Al Jazeera", 'body', GREY)
    c.hline(16, 217, 992, LIGHT_GREY, 1)


def draw_map(c):
    c.text(16, 223, "THE WORLD - 10 REGIONS", 'head', INK)
    c.frame(MAP_X, MAP_Y, MAP_W, MAP_H, LIGHT_GREY, 1)
    for row, ranges in LAND:
        y = MAP_Y + int(row * MAP_H / 48) + 1
        for c0, c1 in ranges:
            for col in range(c0, c1 + 1):
                x = MAP_X + int(col * MAP_W / 96) + 1
                c.rect(x, y, 3, 2, SLATE)
    for num, lat, lon in PINS:
        px = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
        py = MAP_Y + int((75.0 - lat) / 130.0 * MAP_H)
        c.disc(px, py, 9, RED)
        w = c.text_w(str(num), 'body')
        c.text(px - w // 2, py - 7, str(num), 'body', WHITE)
    c.text(16, 421, "NUMBERS MATCH THE STORY GROUPS BELOW", 'body', GREY)


def draw_figures(c):
    x0, y0 = 652, 208
    c.text(x0, 223, "THE DAY IN FIGURES", 'head', INK)
    for i, (num, cap1, cap2) in enumerate(FIGURES):
        bx = x0 + (i % 2) * 186
        by = 233 + (i // 2) * 70
        c.frame(bx, by, 170, 62, LIGHT_GREY, 1)
        c.text(bx + 8, by + 6, num, 'fig', RED)
        c.text(bx + 8, by + 34, cap1, 'body', INK)
        c.text(bx + 8, by + 47, cap2, 'body', INK)


def draw_timeline(c):
    c.text(16, 441, "TIMELINE - SUNDAY 29 NOVEMBER 2026, ALL TIMES UTC", 'head', INK)
    for i, (t, e1, e2) in enumerate(TIMELINE):
        bx = 16 + i * 250
        c.frame(bx, 462, 242, 52, LIGHT_GREY, 1)
        c.text(bx + 8, 466, t, 'head', RED)
        c.text(bx + 8, 484, e1, 'body', INK)
        c.text(bx + 8, 498, e2, 'body', INK)


def draw_stories(c):
    c.text(16, 516, "THE DAY'S NEWS - 43 STORIES", 'head', INK)
    cols = [
        (16, [1, 2, 3, 4, 5]),
        (528, [6, 7, 8, 9, 10]),
    ]
    n = 0
    for x0, regions in cols:
        y = 536
        for reg in regions:
            group = [s for s in STORIES if s[0] == reg]
            name = group[0][1]
            # header: red square with number + region name
            c.rect(x0, y + 1, 16, 16, RED if reg <= 9 else GREY)
            c.text(x0 + (16 - c.text_w(str(reg), 'body')) // 2, y + 2,
                   str(reg), 'body', WHITE)
            c.text(x0 + 22, y, name, 'head', DARK_BLUE)
            y += 18
            for _r, _name, headline, source in group:
                n += 1
                num = "%d." % n
                c.text(x0, y, num, 'body', RED, bold=True)
                # Story headlines in synthetic bold-2 (three draws, 0/1/2px):
                # same advance, no layout shift; strokes get ~2px thicker
                # so the dense list stays present at the ~300px view size.
                c.text(x0 + c.text_w(num, 'body') + 6, y,
                       headline + " - " + source, 'body', INK, bold2=True)
                y += 14
        # sources box under the shorter column
        if x0 == 528:
            c.text(x0, y + 20, "SOURCES", 'head', INK)
            c.text(x0, y + 42, "Reuters, AP, BBC, Al Jazeera, FT, El Pais,", 'body', GREY)
            c.text(x0, y + 56, "TechCrunch, CBS/AFP, NYT, MSF, One Turn, wires", 'body', GREY)
            c.text(x0, y + 72, "One-sided claims are attributed to source;", 'body', GREY)
            c.text(x0, y + 86, "no winner claimed before official results.", 'body', GREY)


def draw_footer(c):
    c.hline(16, 986, 992, LIGHT_GREY, 1)
    c.text_center(512, 990,
                  "Compiled from Reuters, AP, BBC, Al Jazeera, FT, El Pais, TechCrunch, CBS/AFP, NYT, MSF, One Turn and wires",
                  'body', GREY)
    c.text_center(512, 1004,
                  "All times UTC unless noted - one-sided claims are attributed to their source",
                  'body', GREY)


def render():
    c = Canvas(W, H, PAPER)
    draw_masthead(c)
    draw_lead(c)
    draw_map(c)
    draw_figures(c)
    draw_timeline(c)
    draw_stories(c)
    draw_footer(c)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, render())
    print("wrote %s (%d bytes)" % (path, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
