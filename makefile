CC 		= gcc
CFLAGS 	= -c -ansi -Werror -pedantic 
LDFLAGS =
EXE 	= pine-ini_test.exe

test: pine-ini.o pine-test.o
	$(CC) $(LDFLAGS) pine-ini.o pine-test.o -o $(EXE)

pine-ini.o: pine-ini.c pine-ini.h
	$(CC) $(CFLAGS) pine-ini.c -o pine-ini.o

pine-test.o: pine-test.c pine-ini.h 
	$(CC) $(CFLAGS) pine-test.c

.PHONY: clean
clean:
	rm *.o $(EXE)
