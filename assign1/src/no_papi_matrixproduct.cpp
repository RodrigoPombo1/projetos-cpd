#define EXCLUDE_ORIGINAL_MAIN_FUNCTION // so we don't have the papi calls

#include "matrixproduct.cpp"

using namespace std;

#define SYSTEMTIME clock_t

// main but without the papi calls
int main (int argc, char *argv[]) {

	// char c;
	int lin, col, blockSize;
	int op;

	op=1;
	do {
		cout << endl << "1. Multiplication" << endl;
		cout << "2. Line Multiplication" << endl;
		cout << "3. Block Multiplication" << endl;
		cout << "4. Line Multiplication multi-core Listing 1" << endl;
		cout << "5. Line Multiplication multi-core Listing 2" << endl;
		cout << "Selection?: ";
		cin >>op;
		if (op == 0)
			break;
		printf("Dimensions: lins=cols ? ");
   		cin >> lin;
   		col = lin;

		switch (op){
			case 1: 
				OnMult(lin, col);
				break;
			case 2:
				OnMultLine(lin, col);  
				break;
			case 3:
				cout << "Block Size? ";
				cin >> blockSize;
				OnMultBlock(lin, col, blockSize);  
				break;
			case 4:
				OnMultLineMultiCoreListing1(lin, col);
				break;
			case 5:
				OnMultLineMultiCoreListing2(lin, col);
				break;
		}

	}while (op != 0);
}
