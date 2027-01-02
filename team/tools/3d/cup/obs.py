# name: (px,py) ; '-'suffix = x negative side, '+' = positive, '0' = centre line
SZ={'A':(1140,760),'B':(1402,1122),'C':(1122,1402),'D':(1402,1122),'E':(1140,1035),'F':(1140,788),'G':(1402,1122)}
K={'A':'b5a547b5','B':'fd989f01','C':'11ea9f1a','D':'9e37edbd','E':'65e7282c','F':'e4e44311','G':'24a2431a'}
O={
'A':'hubF+ 242 561 hubR+ 859 561 tyF+ 242 641 tyR+ 859 647 dloR+ 850 410 divT+ 697 360 divB+ 678 430 dloF+ 420 437 doorFT+ 398 440 doorFB+ 383 592 doorRT+ 684 431 hanF+ 617 483 hanR+ 680 474 intT+ 790 449 intB+ 732 513 wsT+ 517 356 hlF+ 90 502 hlR+ 167 450 louF+ 213 466 louT+ 360 443 louB+ 350 519 tlT+ 962 463 epRT+ 1130 337 epFB+ 1031 384 epFT+ 1049 344 stF+ 938 392 stR+ 983 417 blT+ 1113 548 blB+ 1085 604 duck+ 1082 415',
'B':'hubF- 680 680 hubR- 322 645 dloR- 396 500 divT- 484 454 divB- 468 522 doorFT- 622 538 doorFB- 617 707 hanF- 471 578 hanR- 438 573 intB- 402 604 hlC- 819 585 hlC+ 1120 588 crest0 1035 618 pad- 971.7 620 pad+ 1091.7 618 hoF- 960 633 hoF+ 1124 632 ducT- 969 580 venO- 840 556 venI- 956 579 venI+ 993 579 venO+ 1018 555 bpTO- 863 668 bpBO- 843 744 bpTI- 954 676 bpMI- 957 693 wsT- 600 452 wsB- 637 537 wsB+ 928 531 stR- 362 503 epFB- 243 471 louT- 650 543 louB- 622 612',
'C':'hlC- 263 807 hlC+ 854 808 hoF- 387 885 hoF+ 733 886 hoR- 291 702 hoR+ 822 702 crest0 560 861 pad- 435 861 pad+ 685 861 ducT- 530 792 ducT+ 590 792 venO- 395 745 venO+ 724 745 venI- 523 791 venI+ 597 791 bpTO- 231 932 bpTO+ 895 932 bpBO- 217 1040 bpBO+ 900 1040 bpTI- 346 951 bpTI+ 775 951 bpMI- 355 977 bpMI+ 767 977 lipC- 154 1040 lipC+ 958 1040 wsB- 297 698 wsB+ 816 698 wsT- 366 572 wsT+ 756 572 epFT- 283 525 epFT+ 827 525',
'D':'hubR- 839 820 hubF- 1155 755 hanF- 963 693 hanR- 923 690 dloR- 750 600 divB- 890 624 dloF- 1022 617 doorFB- 1082 806 tlT- 740 692 stF- 626 609 stR- 603 631 stR+ 349 615 stF+ 392 628 exh+ 341 871 exh- 376 874 rain0 360 788 cup0 363 722 rvT- 697 797 rvB- 707 904 epFB- 708 580 epFB+ 190 562 epRT+ 103 497 ',
'E':'epRT+ 143 256 epRT- 977 244 epFB+ 155 357 epFB- 964 346 exh+ 534 707 exh- 589 706 rain0 562 607 cup0 562 524 tlT+ 206 522 tlT- 918 517 rvB+ 176 738 rvB- 948 738 blB+ 180 768 blB- 945 766 stR+ 361 416 stR- 756 413',
'F':'hubF+ 464 590 hubR+ 877 597 hanF+ 713 522 hanR+ 750 522 dloR+ 823 465 divB+ 727 476 dloF+ 558 474 doorFT+ 551 476 doorFB+ 551 624 intT+ 827 497 intB+ 788 552 hlC+ 337 508 crest0 160 532 pad+ 207 531 pad- 120 532 bpTI+ 210 577 bpBO+ 303 636 epRT+ 1037 402 epFB+ 980 444 stR+ 882 474 stF+ 863 463 louB+ 538 550 wsT+ 598 407 ',
'G':'hubR- 418 711 hubF- 1022 718 dloR- 436 562 divB- 594 583 hanF- 655 634 hanR- 593 632 doorFT- 872 590 doorFB- 888 746 intT- 489 600 intB- 533 641 epRT- 161 487 epFB- 254 532 tlT- 310 618 tyR- 418 793 tyF- 1022 797 louB- 920 673'}
def parse():
    R=[]
    for c,s in O.items():
        t=s.split()
        for i in range(0,len(t),3): R.append((c,t[i][:-1],{'-':-1,'+':1,'0':0}[t[i][-1]],float(t[i+1]),float(t[i+2])))
    return R
