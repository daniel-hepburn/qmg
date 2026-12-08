from game.card import Suit, Value, Card
from game.deck import Deck
from game.player import Player

#do I even need turnmanager?
class TurnManager:
    def __init__(self, player_count):
        self.round_number = 0
        self.current_player_index = -1
        self.player_count = player_count

    
    def next_round(self):
        self.round_number += 1

    def next_player(self):
        self.current_player_index = (self.current_player_index + 1) % self.player_count

class Game:
    def __init__(self, player_names):
        #define key attributes & check players are valid
        self.player_names = player_names
        self.player_count = len(player_names)

        self._validate_players(player_names)

        self.game_in_progress = True
        self.declared = None

        #initialise and shuffle the deck, and create an empty bin to store discards
        self.deck = Deck()
        self.deck.shuffle()
        self.bin = []

        #initialise all the players into a nested list, then deal 6 cards to each
        self.players = [Player(pn) for pn in player_names]
        self._deal_initial_hands()

        self.turn_manager = TurnManager(self.player_count)


    def _validate_players(self, player_names):
        #check that a valid number of players was entered
        if self.player_count == 0:
            raise ValueError("Please enter at least 1 player name.")
        elif self.player_count > 8:
            raise ValueError("Please enter no more than 8 player names.")

        #check names are unique
        unique_names = list(set(self.player_names))
        if len(unique_names) != self.player_count:
            raise ValueError("Please enter unique names.")


    def _deal_initial_hands(self):
        #deal and print each player's hand
        print("Shuffling the deck & dealing 6 cards to each player:")
        for p in self.players:
            for i in range(6):
                p.hand.append(self.deck.draw_card())

            print(f"{p}'s hand: {p.hand}")


    def end(self):
        #announce that the game is over & who declared
        print(f"Game over. {self.declared} declared.")

        #determine & announce scores & winners
        winners = self._get_winners()  
        self._announce_scores(winners)
        
    
    def _declare(self,player):
        self.declared = player
        self.game_in_progress = False
    
    
    def _get_winners(self):
        self.final_scores = [int(player.score()) for player in self.players]
        self.winning_score = min(self.final_scores)
        winner_list = [str(player) for player in self.players if player.score() == self.winning_score]
        return winner_list


    def _announce_scores(self, winners):
        winner_count = len(winners)
        for i in range(self.player_count):
            print(f"{self.player_names[i]} had a score of {self.final_scores[i]}")

        if winner_count == 1:
            winner = winners[0]
            print(f"{winner} won with a score of {self.winning_score}")
        elif winner_count > 1:
            print(f"It's a {winner_count}-way tie between {", ".join(winners)}, with a score of {self.winning_score}")
            

    def play_or_declare(self, player):
        draw_or_declare = self.input_draw_declare(player)
        if draw_or_declare == "draw":
            self.play_turn(player)
        
        elif draw_or_declare == "declare":
            self._declare(player)
        else:
            raise ValueError("You must either draw a card or declare.")


    def play_turn(self, player: Player):
        self._ensure_deck_not_empty()
        drawn = self.deck.draw_card()
        print(f"You drew {drawn}.")
        swap_available = False

        destination = self._get_drawn_destination()

        if destination == 0 and drawn.value in [11.12]:
            swap_available = True

        self._send_drawn(player, drawn, destination)

        if swap_available:
            self.discard_opportunity()
            self.offer_swap(player, drawn.value)
            #need to finish swap process here
            #use_or_ignore = self.input_use_ignore
            #if use_or_ignore == "use":
                #self.use_swap(player, value)

            #elif:
            #else:

    def _ensure_deck_not_empty(self):
        """
        if the deck is empty, shuffle the bin into a new deck
        """
        if len(self.deck.cards) == 0:
            print("Deck is empty. Shuffling the bin into a new deck.")
            for i in range(len(self.bin)):
                self.deck.cards.append(self.bin.pop())
            self.deck.shuffle()
            

    def _get_drawn_destination(self):
        keep_or_discard = self.input_keep_discard()

        if keep_or_discard == "keep":
            print("You must choose a card from your own hand to swap out.")
            destination = self.input_select_card()
            
        elif keep_or_discard == "discard":
            destination = 0
        
        else:
            raise ValueError("You must either keep or discard.")

        return destination


    def _send_drawn(self, player, drawn, destination):
        if destination == 0:
            pass

        elif 1 <= destination <= 6:
            index = destination - 1
            if self._validate_position_filled(player, index):
                drawn, player.hand[index] = player.hand[index], drawn
            else:
                raise ValueError("You must choose a position containing a card.")
            
        else:
            raise ValueError("Destination must be integer, 0 -- 6. inclusive.")

        self.bin.append(drawn)


    def offer_swap(self, player: Player, value: int):
        if value == 11:
            rank = "Jack"
            swap_type = "a seen swap"
        elif value == 12:
            rank = "Queen"
            swap_type = "an unseen swap"
        else:
            #pass
            raise ValueError("Cannot make a swap with value other than 11 or 12.")
        
        print(f"{player.name}, you discarded a {rank}. This means you can make {swap_type}.")
        use_or_ignore = self.input_use_ignore()
        return use_or_ignore
    
        #rest into new function
        #use_or_ignore = self.offer_swap(player, value)
        #if use_or_ignore == use: self.use_swap(player, value)
        #elif use_or_ignore == ignore: something else


    def use_swap(self, player: Player, value: int):

        own_card = None
        opp_card = None

        print("You must now choose a player to swap with.")
        victim = self.input_select_player(player)

        print("You must choose a card from your own hand.")
        own_card_index = self.input_select_card() - 1

        print("You must choose a card from your opponent's hand.")
        opp_card_index = self.input_select_card() - 1

        own_card = player.hand[own_card_index]
        opp_card = victim.hand[opp_card_index]

        if value == 11:
            print(f"Your card: {own_card}.\n{victim.name}'s card: {opp_card}")

        print("Do you wish to fulfil the swap?")
        swap_or_retain = self.input_swap_retain()

        if swap_or_retain == "swap":
            pass
        elif swap_or_retain == "retain":
            print("Swap terminated.")
            return None
        else:
            raise ValueError("You must either swap or retain your card.")
        
        player.hand[own_card_index] = opp_card
        victim.hand[opp_card_index] = own_card
        print("Swap successful!")        
    

    def discard_opportunity(self):
        if not self.game_in_progress:
            return "You can no longer discard as the game has finished."
        players_not_out = self._get_players_not_out()
        for player in players_not_out:
            self.offer_discard(player)


    def _get_players_not_out(self):
        players_not_out = [p for p in self.players if  not p.is_out]
        return players_not_out


    def offer_discard(self, player: Player):
        print(f"{player.name}, you may now discard on {self.bin[-1]}")

        while not player.is_out:
            discard_or_skip = self.input_discard_skip()
            if discard_or_skip == "skip":
                break
            elif discard_or_skip == "discard":
                discard_index = self.input_select_card() - 1
                self._attempt_discard(player, discard_index)


    def _validate_discard(self, discard):
        if len(self.bin) == 0:
            return False
        elif discard.value == self.bin[-1].value:
            return True
        else:
            return False


    def _validate_position_filled(self, player: Player, index: int):
        test = player.hand[index]
        if test == None:
            return False
        elif type(test) is Card:
            return True
        else:
            raise TypeError(f"Object of type {type(test)} found where expecting NoneType or Card.")

        
    def _attempt_discard(self, player, discard_index):
        discard = player.hand[discard_index]
        if self._validate_position_filled(player, discard_index):
            if self._validate_discard(discard):
                self._single_discard(player, discard_index)
                print("You may now discard again")

            else:
                print(f"You tried to discard illegally. You're out!")
                player.is_out = True
                
        else:
            print(f"No card found in position {discard_index + 1}")        


    def _single_discard(self, player, discard_index):
        discard = player.hand[discard_index]
        player.hand[discard_index] = None
        self.bin.append(discard)
        print(f"You successfully discarded {discard}")


    #runs the methods of the game in the correct logical order
    def run(self):
        while self.game_in_progress:
            self.turn_manager.next_round()
            for player in self.players:
                if self.game_in_progress:
                    self.turn_manager.next_player()
                    if player.is_out:
                        pass
                    else:
                        self.play_or_declare(player)
                        self.discard_opportunity()
                else:
                    break
        self.end()




    ###***dedicated input methods follow:***###

    #declare or draw a card
    def input_draw_declare(self, player):
        print(f"{player.name}'s turn.")
        decision = input("Enter 'draw' to draw a card. Enter 'declare' to declare and end the game.")
        return decision

    #keep/discard a drawn card
    def input_keep_discard(self):
        decision = input("Enter 'keep' to keep this card. Enter 'discard' to discard it.")
        return decision

    #discard onto the bin or skip
    def input_discard_skip(self):
        decision = input("Enter 'discard' to discard a card. Enter 'skip' to skip.")
        return decision
    
    #use/ignore an 'action' card (Jack/Queen)
    def input_use_ignore(self):
        decision = input("Enter 'use' to use this card's action. Enter 'ignore' to ignore its action.")
        return decision

    #swap or retain own card (for seen swaps)
    def input_swap_retain(self):
        decision = input("Enter 'swap' to swap cards with your opponent. Enter 'retain' to keep your card.")
        return decision

    #select a card from a hand
    def input_select_card(self):
        decision = int(input(f"Enter a card's position, 1-6, which you would like to select."))
        return decision

    #select a player to swap with
    def input_select_player(self, player):
        pn = input(f"Please select a player by entering a name from the following list: {", ".join([p.name for p in self.players if not p.is_out and p != player])}")
        index = self.player_names.index(pn)
        decision = self.players[index]
        return decision